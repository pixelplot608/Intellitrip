"""
Partial regeneration: (A) refill one slot, (B) full day regenerate preserving locked items.
"""
from __future__ import annotations

import copy
import random
from typing import Any

from app.services.itinerary_data import get_destination_data
from app.services.smart_planner.duration_heuristics import get_activity_duration_minutes
from app.services.smart_planner.time_scheduler import build_timed_slots, get_travel_minutes
from app.services.smart_planner.fatigue_model import insert_rests, compute_fatigue_score


def _minutes_to_time(m: int) -> str:
    h = (m // 60) % 24
    mi = m % 60
    return f"{h:02d}:{mi:02d}"


def _time_to_minutes(t: str) -> int:
    if not t or ":" not in t:
        return 9 * 60
    parts = t.strip().split(":")
    h = int(parts[0]) if parts[0].isdigit() else 9
    m = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
    return h * 60 + m


def refill_slot(
    day_plan: dict[str, Any],
    slot_index: int,
    destination: str,
    interests: list[str] | None,
    new_activity: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Replace only the activity at slot_index. Recompute start/end for that slot and
    shift downstream times. Uses real_attractions / real_restaurants when available.
    """
    activities = list(day_plan.get("activities") or [])
    if slot_index < 0 or slot_index >= len(activities):
        return day_plan
    dest_data = get_destination_data(destination) or {}
    top_places = dest_data.get("top_places") or []
    attractions = dest_data.get("real_attractions") or []
    restaurants = dest_data.get("real_restaurants") or []

    if not new_activity:
        current = activities[slot_index]
        current_title = (current.get("title") or "").strip().lower()
        used = {(a.get("title") or "").strip().lower() for i, a in enumerate(activities) if i != slot_index and a.get("title")}
        dur = current.get("duration_minutes") or 60

        # Meal slot: pick real restaurant
        if current_title.startswith("lunch") or current_title.startswith("dinner") or current_title.startswith("breakfast"):
            meal = "lunch"
            if current_title.startswith("dinner"):
                meal = "dinner"
            elif current_title.startswith("breakfast"):
                meal = "breakfast"
            if restaurants:
                candidates = [r for r in restaurants if (r.get("meal") or "lunch").lower() == meal]
                if not candidates:
                    candidates = list(restaurants)
                r = random.choice(candidates)
                label = f"{meal.capitalize()} — {r.get('name', '')}, {r.get('area', '')}"
                if label.strip().lower() not in used:
                    new_activity = {
                        "title": label,
                        "category": "rest",
                        "duration_minutes": dur,
                        "why_chosen": r.get("why"),
                    }
            if not new_activity and top_places:
                chosen = random.choice(top_places)
                new_activity = {"title": chosen, "category": "sightseeing_general", "duration_minutes": dur}
        elif attractions:
            available = [a for a in attractions if (a.get("name") or "").strip().lower() not in used]
            if not available:
                available = list(attractions)
            att = random.choice(available)
            name = att.get("name", "").strip() or "Sightseeing"
            new_activity = {
                "title": name,
                "category": att.get("category") or "sightseeing_general",
                "duration_minutes": dur,
                "why_chosen": att.get("why"),
            }
        elif top_places:
            chosen = random.choice(top_places)
            new_activity = {
                "title": chosen,
                "category": "sightseeing_general",
                "duration_minutes": dur,
            }

    if not new_activity:
        return day_plan
    new_activity = dict(new_activity)
    if "id" in activities[slot_index]:
        new_activity["id"] = activities[slot_index]["id"]
    if activities[slot_index].get("locked"):
        new_activity["locked"] = True
    activities[slot_index] = new_activity
    # Start time for slot_index = end of previous
    prev_end = "09:00"
    if slot_index > 0:
        prev_end = activities[slot_index - 1].get("end_time") or "09:00"
    start_min = _time_to_minutes(prev_end) + 5  # slack
    for i in range(slot_index, len(activities)):
        act = activities[i]
        dur = act.get("duration_minutes") or 60
        travel = act.get("travel_time_minutes") or (0 if i == 0 else 10)
        buf = act.get("buffer_minutes") or 5
        total = dur + travel + buf
        act["start_time"] = _minutes_to_time(start_min)
        act["end_time"] = _minutes_to_time(start_min + total)
        start_min += total + 5
    day_plan["activities"] = activities
    day_plan["fatigue_score"] = round(compute_fatigue_score(activities), 1)
    return day_plan


def regenerate_day(
    day_plan: dict[str, Any],
    destination: str,
    interests: list[str] | None,
    locked_activity_ids: list[str] | None = None,
    build_fn: callable = None,
) -> dict[str, Any]:
    """
    Rebuild full day plan. Preserve activities with id in locked_activity_ids.
    build_fn(destination, day_number, date, interests) -> day_plan; if None, caller must inject.
    """
    locked_activity_ids = locked_activity_ids or []
    if not build_fn:
        return day_plan
    day_num = day_plan.get("day_number") or day_plan.get("day", 1)
    date_str = day_plan.get("date") or ""
    city = day_plan.get("city") or destination
    new_plan = build_fn(destination, day_num, date_str, interests, city)
    if not new_plan:
        return day_plan
    new_activities = new_plan.get("activities") or []
    locked_activities = [a for a in (day_plan.get("activities") or []) if a.get("id") in locked_activity_ids and a.get("locked")]
    if not locked_activities:
        return new_plan
    # Merge: place locked at their preferred time positions, fill rest with new
    # Simplified: append locked at start, then new activities that don't duplicate
    existing_titles = { (a.get("title") or "").strip().lower() for a in locked_activities }
    merged = list(locked_activities)
    for a in new_activities:
        t = (a.get("title") or "").strip().lower()
        if t and t not in existing_titles:
            merged.append(a)
            existing_titles.add(t)
    # Re-run time scheduler on merged
    dists = [0.0] * len(merged)
    traffic = 0.4
    crowd_levels = ["medium"] * len(merged)
    first_start = merged[0].get("start_time") if merged else "09:00"
    last_end = "21:00"
    from app.services.smart_planner.time_scheduler import build_timed_slots
    merged = build_timed_slots(merged, first_start, last_end, dists, traffic, crowd_levels)
    new_plan["activities"] = merged
    new_plan["fatigue_score"] = round(compute_fatigue_score(merged), 1)
    return new_plan
