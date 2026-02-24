"""
Smart itinerary engine: build human-like, time-accurate day plans with full structure.
"""
from __future__ import annotations

import random
import uuid
from typing import Any

from app.services.itinerary_data import get_destination_data
from app.services.smart_planner.duration_heuristics import get_activity_duration_minutes
from app.services.smart_planner.time_scheduler import build_timed_slots
from app.services.smart_planner.fatigue_model import insert_rests, compute_fatigue_score
from app.services import google_places as gp


def _slot_type_to_category(slot_type: str, suggestion: str) -> str:
    if slot_type == "break":
        if "lunch" in (suggestion or "").lower():
            return "lunch"
        if "breakfast" in (suggestion or "").lower():
            return "breakfast"
        if "dinner" in (suggestion or "").lower():
            return "dinner"
        return "rest"
    if "dinner" in (suggestion or "").lower() or "nightlife" in (suggestion or "").lower():
        return "dinner" if "dinner" in (suggestion or "").lower() else "evening_nightlife"
    if "museum" in (suggestion or "").lower():
        return "museum_small"
    if "park" in (suggestion or "").lower() or "garden" in (suggestion or "").lower():
        return "park_garden"
    if "shopping" in (suggestion or "").lower() or "market" in (suggestion or "").lower():
        return "shopping"
    if "beach" in (suggestion or "").lower() or "sunset" in (suggestion or "").lower():
        return "beach_relax"
    if "trek" in (suggestion or "").lower() or "hill" in (suggestion or "").lower():
        return "trek_outdoor"
    return "sightseeing_general"


def generate_smart_day_plan(
    destination: str,
    day_number: int,
    date: str,
    interests: list[str] | None = None,
    travel_style: str = "normal",
    city: str | None = None,
    crowd_level: str = "medium",
    user_profile: dict[str, Any] | None = None,
    day_start: str = "09:00",
    day_end: str = "21:00",
    max_major_activities: int = 6,
    rest_after_n: int = 2,
) -> dict[str, Any]:
    """
    Generate one day in the required structured format:
    { day, city, fatigue_score, activities: [ { id, title, start_time, end_time, duration_minutes,
      travel_time_minutes, buffer_minutes, category, editable, alternatives_available } ] }
    """
    dest_data = get_destination_data(destination)
    if not dest_data:
        return {
            "day": day_number,
            "date": date,
            "city": city or destination,
            "fatigue_score": 0,
            "activities": [],
        }
    top_places = dest_data.get("top_places") or []
    default_slots = dest_data.get("default_slots") or []
    activities_by_interest = dest_data.get("activities_by_interest") or {}
    attractions = dest_data.get("real_attractions") or []
    restaurants = dest_data.get("real_restaurants") or []
    interests = interests or []

    used_attraction_names: set[str] = set()
    previous_area: str | None = None

    def _meal_from_slot(slot: dict, suggestion: str) -> str | None:
        s = (suggestion or "").lower()
        if "lunch" in s:
            return "lunch"
        if "dinner" in s or "nightlife" in s:
            return "dinner"
        if "breakfast" in s:
            return "breakfast"
        slot_type = (slot.get("type") or "").lower()
        if slot_type == "break":
            time_slot = (slot.get("time_slot") or "").lower()
            if "12" in time_slot or "13" in time_slot or "11" in time_slot:
                return "lunch"
            if "20" in time_slot or "19" in time_slot or "21" in time_slot or "18" in time_slot:
                return "dinner"
            if "08" in time_slot or "09" in time_slot or "07" in time_slot:
                return "breakfast"
            return "lunch"
        return None

    def _pick_restaurant(meal: str) -> dict[str, Any] | None:
        candidates = [r for r in restaurants if (r.get("meal") or "").lower() == meal]
        if not candidates:
            candidates = [r for r in restaurants if meal in (r.get("meal") or "").lower()]
        if not candidates:
            candidates = list(restaurants)
        if not candidates:
            return None
        return random.choice(candidates)

    def _pick_attraction(prefer_area: str | None) -> dict[str, Any] | None:
        if not attractions:
            return None
        available = [a for a in attractions if (a.get("name") or "").strip() not in used_attraction_names]
        if not available:
            available = list(attractions)
        if prefer_area:
            same_area = [a for a in available if (a.get("area") or "").strip() == prefer_area]
            if same_area:
                chosen = random.choice(same_area)
                used_attraction_names.add((chosen.get("name") or "").strip())
                return chosen
        chosen = random.choice(available)
        used_attraction_names.add((chosen.get("name") or "").strip())
        return chosen

    # Build raw activity list from slots using real places
    raw_activities = []
    for i, slot in enumerate(default_slots):
        suggestions = slot.get("suggestions") or ["Sightseeing"]
        slot_type = slot.get("type") or "outdoor"
        suggestion = suggestions[0] if suggestions else "Sightseeing"
        category = _slot_type_to_category(slot_type, suggestion)
        meal = _meal_from_slot(slot, suggestion)

        if meal and restaurants:
            rest = _pick_restaurant(meal)
            if rest:
                meal_label = meal.capitalize()
                place_name = f"{meal_label} — {rest.get('name', '')}, {rest.get('area', '')}"
                desc = rest.get("why") or ""
                if rest.get("cuisine") or rest.get("rating"):
                    extra = f"({rest.get('cuisine', '')}, {rest.get('rating', '')})"
                    if desc:
                        desc = f"{extra} {desc}"
                    else:
                        desc = extra
                why_text = desc or "Meal slot placed at a natural time."
                raw_activities.append({
                    "title": place_name,
                    "category": category,
                    "duration_minutes": get_activity_duration_minutes(place_name, slot_type, category, "medium", travel_style, crowd_level, 12 if meal == "lunch" else 20),
                    "slot_type": slot_type,
                    "why_chosen": why_text,
                    "area": rest.get("area"),
                })
                previous_area = rest.get("area")
                continue

        if attractions:
            att = _pick_attraction(previous_area)
            if att:
                place_name = att.get("name") or suggestion
                why_text = att.get("why") or "Popular for this destination and fits the time window."
                start_hour = 9
                if slot.get("time_slot") and "-" in str(slot.get("time_slot", "")):
                    part = str(slot["time_slot"]).strip().split("-")[0].strip()
                    if part[:2].isdigit():
                        start_hour = int(part[:2])
                duration = get_activity_duration_minutes(place_name, slot_type, category, "medium", travel_style, crowd_level, start_hour)
                raw_activities.append({
                    "title": place_name,
                    "category": category,
                    "duration_minutes": duration,
                    "slot_type": slot_type,
                    "why_chosen": why_text,
                    "area": att.get("area"),
                })
                previous_area = att.get("area")
                continue

        place_idx = (day_number - 1 + i) % len(top_places) if top_places else 0
        place_name = top_places[place_idx] if top_places else suggestion
        if " — " not in place_name and suggestion != place_name:
            place_name = f"{suggestion} — {place_name}"
        start_hour = 9
        if slot.get("time_slot") and "-" in str(slot.get("time_slot", "")):
            part = str(slot["time_slot"]).strip().split("-")[0].strip()
            if part[:2].isdigit():
                start_hour = int(part[:2])
        duration = get_activity_duration_minutes(place_name, slot_type, category, "medium", travel_style, crowd_level, start_hour, 0)
        raw_activities.append({
            "title": place_name,
            "category": category,
            "duration_minutes": duration,
            "slot_type": slot_type,
            "why_chosen": _why_chosen({"title": place_name, "category": category}, interests, destination),
        })

    # Cap major activities, insert rests (profile-aware when provided)
    raw_activities = insert_rests(raw_activities, max_major=max_major_activities, rest_after_n=rest_after_n)

    # Distance-aware: same area = shorter travel, different area = longer
    distances_km = [0.0]
    for j in range(1, len(raw_activities)):
        prev_area = (raw_activities[j - 1].get("area") or "").strip()
        curr_area = (raw_activities[j].get("area") or "").strip()
        if prev_area and curr_area and prev_area == curr_area:
            distances_km.append(round(random.uniform(1.0, 3.0), 1))
        else:
            distances_km.append(round(random.uniform(4.0, 10.0), 1))
    crowd_levels = [crowd_level] * len(raw_activities)

    # Build timed slots (profile-aware day window when provided)
    timed = build_timed_slots(
        raw_activities,
        day_start,
        day_end,
        distances_km=distances_km,
        traffic_level=0.4,
        crowd_levels=crowd_levels,
    )

    # Add id, editable, alternatives_available, why_chosen
    activities_out = []
    for a in timed:
        activities_out.append({
            "id": str(uuid.uuid4())[:8],
            "title": a.get("title") or "Activity",
            "start_time": a.get("start_time") or "09:00",
            "end_time": a.get("end_time") or "10:00",
            "duration_minutes": a.get("duration_minutes") or 60,
            "travel_time_minutes": a.get("travel_time_minutes") or 0,
            "buffer_minutes": a.get("buffer_minutes") or 0,
            "category": a.get("category") or "sightseeing_general",
            "editable": True,
            "alternatives_available": True,
            "locked": False,
            "why_chosen": a.get("why_chosen") or _why_chosen(a, interests, destination),
        })

    # Enrich with real Google Places data when API key is set (rating >= 4, reviews >= 100)
    activities_out = _enrich_activities_with_google(activities_out, city or destination)

    fatigue = round(compute_fatigue_score(activities_out), 1)

    return {
        "day": day_number,
        "date": date,
        "city": city or destination,
        "fatigue_score": fatigue,
        "activities": activities_out,
    }


def _search_query_from_title(title: str) -> str:
    """Extract a short place name for Google search from activity title."""
    t = (title or "").strip()
    if " — " in t:
        # e.g. "Breakfast — Gunpowder, Assagao" -> "Gunpowder Assagao"
        part = t.split(" — ", 1)[1].strip()
        return part.split(",")[0].strip() or t
    return t


def _enrich_activities_with_google(activities: list[dict[str, Any]], city: str) -> list[dict[str, Any]]:
    """Attach real rating, reviews, address, photos from Google Places when available. No-op if no API key."""
    out = []
    for a in activities:
        act = dict(a)
        query = _search_query_from_title(act.get("title") or "")
        if query:
            place = gp.find_best_place_for_itinerary(query, city)
            if place:
                act["rating"] = place.get("rating")
                act["reviews"] = place.get("reviews")
                act["address"] = place.get("address") or ""
                act["photos"] = place.get("photos") or []
                if place.get("place_id"):
                    act["place_id"] = place["place_id"]
                if place.get("lat") is not None:
                    act["lat"] = place["lat"]
                if place.get("lng") is not None:
                    act["lng"] = place["lng"]
        out.append(act)
    return out


def _why_chosen(activity: dict, interests: list[str], destination: str) -> str:
    """Short explanation for tooltip."""
    cat = activity.get("category") or ""
    title = (activity.get("title") or "").lower()
    reasons = []
    if interests:
        for i in interests:
            if i and i.lower() in title:
                reasons.append(f"Matches your interest in {i}.")
                break
    if "breakfast" in cat or "lunch" in cat or "dinner" in cat:
        reasons.append("Meal slot placed at a natural time.")
    elif "rest" in cat:
        reasons.append("Break inserted to keep the day breathable.")
    else:
        reasons.append("Popular for this destination and fits the time window.")
    return " ".join(reasons) if reasons else "Recommended for this destination."


def generate_smart_itinerary(
    destination: str,
    start_date: str,
    end_date: str,
    interests: list[str] | None = None,
    travel_style: str = "normal",
    user_profile: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """
    Generate full multi-day smart itinerary. Returns list of day plans.
    Uses user_profile for travel_rhythm (day start/end) and activity_intensity.
    """
    from datetime import datetime, timedelta
    try:
        start = datetime.strptime(start_date[:10], "%Y-%m-%d").date()
        end = datetime.strptime(end_date[:10], "%Y-%m-%d").date()
    except Exception:
        return []
    if end < start:
        end = start
    days_count = (end - start).days + 1
    day_start = "09:00"
    day_end = "21:00"
    max_major = 6
    rest_after_n = 2
    if user_profile:
        rhythm = (user_profile.get("travel_rhythm") or "").lower()
        if "early" in rhythm or "sunrise" in rhythm:
            day_start = "07:00"
            day_end = "20:00"
        elif "night" in rhythm or "owl" in rhythm:
            day_start = "10:00"
            day_end = "23:00"
        traits = user_profile.get("derived_traits") or {}
        intensity = (traits.get("activity_intensity") or "").lower()
        if intensity == "high":
            max_major = 8
            rest_after_n = 3
        elif intensity == "light":
            max_major = 4
            rest_after_n = 1
    result = []
    for d in range(days_count):
        day_date = start + timedelta(days=d)
        day_plan = generate_smart_day_plan(
            destination=destination,
            day_number=d + 1,
            date=day_date.isoformat(),
            interests=interests,
            travel_style=travel_style,
            city=destination,
            user_profile=user_profile,
            day_start=day_start,
            day_end=day_end,
            max_major_activities=max_major,
            rest_after_n=rest_after_n,
        )
        result.append(day_plan)
    return result
