"""
Alternative suggestions for a time slot: nearby, interest-matched, not in itinerary, time-fit.
"""
from __future__ import annotations

import random
from typing import Any

from app.services.itinerary_data import get_destination_data
from app.services.smart_planner.duration_heuristics import get_activity_duration_minutes


def get_alternatives_for_slot(
    destination: str,
    slot_start_time: str,
    slot_duration_minutes: int,
    current_activity_title: str,
    interests: list[str] | None,
    existing_titles: list[str],
    max_suggestions: int = 5,
) -> list[dict[str, Any]]:
    """
    Return alternative activities for this time slot:
    - Prefer real_attractions and real_restaurants when available
    - NOT already in existing_titles
    - Time-fit: suggested duration <= slot_duration_minutes + 15
    """
    dest_data = get_destination_data(destination)
    if not dest_data:
        return []
    existing_set = {t.strip().lower() for t in existing_titles if t}
    candidates = []

    attractions = dest_data.get("real_attractions") or []
    restaurants = dest_data.get("real_restaurants") or []
    top_places = dest_data.get("top_places") or []
    by_interest = dest_data.get("activities_by_interest") or {}

    # Real attractions as candidates
    for a in attractions:
        name = (a.get("name") or "").strip()
        if name and name.lower() not in existing_set:
            candidates.append({
                "title": name,
                "category": a.get("category") or "sightseeing_general",
                "why_chosen": a.get("why"),
            })

    # If current slot looks like a meal, add restaurant alternatives
    title_lower = (current_activity_title or "").strip().lower()
    if title_lower.startswith("lunch") or title_lower.startswith("dinner") or title_lower.startswith("breakfast"):
        meal = "lunch"
        if title_lower.startswith("dinner"):
            meal = "dinner"
        elif title_lower.startswith("breakfast"):
            meal = "breakfast"
        for r in restaurants:
            if (r.get("meal") or "lunch").lower() != meal:
                continue
            label = f"{meal.capitalize()} — {r.get('name', '')}, {r.get('area', '')}"
            if label.strip().lower() not in existing_set:
                candidates.append({
                    "title": label,
                    "category": "rest",
                    "why_chosen": r.get("why"),
                })

    # Fallback: top_places and interest-based
    if not candidates:
        for p in top_places:
            if p and p.strip().lower() not in existing_set:
                candidates.append({"title": p, "category": "sightseeing_general"})
        for interest_key, suggestions in by_interest.items():
            interest_lower = interest_key.lower()
            if interests and not any(interest_lower in (i or "").lower() for i in interests):
                continue
            for s in suggestions:
                if s and s.strip().lower() not in existing_set:
                    candidates.append({"title": s, "category": "sightseeing_general"})

    # Dedupe by title
    seen = set()
    unique = []
    for c in candidates:
        t = (c.get("title") or "").strip().lower()
        if t and t not in seen:
            seen.add(t)
            unique.append(c)
    # Time-fit: get duration for each; keep only if duration <= slot_duration + 15
    hour = 10
    if slot_start_time and ":" in slot_start_time:
        part = slot_start_time.strip().split(":")[0]
        if part.isdigit():
            hour = int(part)
    out = []
    for c in unique[: max_suggestions * 2]:
        dur = get_activity_duration_minutes(c["title"], "", c.get("category"), "medium", "normal", "medium", hour)
        if dur <= slot_duration_minutes + 15:
            c["duration_minutes"] = dur
            out.append(c)
        if len(out) >= max_suggestions:
            break
    if len(out) < max_suggestions:
        for c in unique:
            if c in out:
                continue
            dur = get_activity_duration_minutes(c["title"], "", c.get("category"), "medium", "normal", "medium", hour)
            c["duration_minutes"] = dur
            out.append(c)
            if len(out) >= max_suggestions:
                break
    return out[:max_suggestions]
