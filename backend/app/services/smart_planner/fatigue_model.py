"""
Fatigue model: real calculated score from schedule data (duration, count, travel, intensity, breaks).
No random or hardcoded fatigue. Used for rest insertion and day-level fatigue display.
"""
from __future__ import annotations

import random
from typing import Any

# Activity category -> intensity weight (1=low, 2=medium, 3=high). Meals/rest=0.
INTENSITY_WEIGHT: dict[str, float] = {
    "breakfast": 0,
    "lunch": 0,
    "dinner": 0,
    "cafe_break": 0,
    "rest": 0,
    "luxury_dining": 0,
    "beach_relax": 1,
    "park_garden": 1,
    "museum_small": 1,
    "landmark_photo": 1,
    "sightseeing_general": 2,
    "temple_heritage": 2,
    "museum_major": 2,
    "shopping": 2,
    "market": 2,
    "trek_outdoor": 3,
    "evening_nightlife": 3,
}

# Activity category -> energy cost (0=rest, 1=low, 2=moderate, 3=high) for insert_rests
ENERGY_COST: dict[str, int] = {
    "breakfast": 0,
    "lunch": 0,
    "dinner": 0,
    "cafe_break": 0,
    "rest": 0,
    "luxury_dining": 0,
    "museum_small": 1,
    "museum_major": 2,
    "park_garden": 1,
    "shopping": 2,
    "landmark_photo": 1,
    "temple_heritage": 2,
    "beach_relax": 1,
    "trek_outdoor": 3,
    "market": 2,
    "evening_nightlife": 2,
    "sightseeing_general": 2,
}

MAX_MAJOR_ACTIVITIES_PER_DAY = 6
REST_AFTER_N_ACTIVITIES = 2

KM_PER_TRAVEL_MINUTE = 25.0 / 60.0
MIN_BREAK_MINUTES = 45
NO_BREAK_PENALTY = 8
FATIGUE_NORMALIZE_DIVISOR = 2.5


def _minutes_between(end_time: str, start_time: str) -> float:
    def parse(t: str) -> int:
        if not t or ":" not in t:
            return 0
        parts = t.strip().split(":")
        h = int(parts[0]) if parts[0].isdigit() else 0
        m = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        return h * 60 + m
    return float(parse(start_time) - parse(end_time))


def _is_rest_or_meal(category: str) -> bool:
    return category in ("breakfast", "lunch", "dinner", "rest", "cafe_break", "luxury_dining")


def compute_fatigue_score(activities: list[dict[str, Any]]) -> float:
    """
    Compute 0-100 fatigue from real schedule data: duration, count, travel km,
    intensity weights, and no-break penalty when gap < 45 min between non-rest activities.
    """
    if not activities:
        return 0.0

    total_duration_min = 0.0
    total_travel_min = 0.0
    intensity_sum = 0.0
    non_rest_count = 0
    no_break_penalty = 0.0

    for i, a in enumerate(activities):
        cat = (a.get("category") or "sightseeing_general").lower()
        dur = float(a.get("duration_minutes") or 0)
        travel_min = float(a.get("travel_time_minutes") or 0)

        total_duration_min += dur
        total_travel_min += travel_min
        intensity_sum += INTENSITY_WEIGHT.get(cat, 2)
        if not _is_rest_or_meal(cat):
            non_rest_count += 1

        if i > 0 and not _is_rest_or_meal(cat):
            prev = activities[i - 1]
            prev_cat = (prev.get("category") or "").lower()
            if not _is_rest_or_meal(prev_cat):
                prev_end = prev.get("end_time") or "09:00"
                this_start = a.get("start_time") or "09:00"
                gap_min = _minutes_between(prev_end, this_start)
                free_min = gap_min - travel_min
                if free_min < MIN_BREAK_MINUTES:
                    no_break_penalty += NO_BREAK_PENALTY

    activity_hours = total_duration_min / 60.0
    total_travel_km = total_travel_min * KM_PER_TRAVEL_MINUTE

    raw = (
        (activity_hours * 8)
        + (non_rest_count * 5)
        + (total_travel_km * 0.8)
        + (intensity_sum * 4)
        + no_break_penalty
    )
    score = min(100.0, raw / FATIGUE_NORMALIZE_DIVISOR)
    return max(0.0, round(score, 1))


def insert_rests(
    activities: list[dict[str, Any]],
    max_major: int = MAX_MAJOR_ACTIVITIES_PER_DAY,
    rest_after_n: int = REST_AFTER_N_ACTIVITIES,
) -> list[dict[str, Any]]:
    """
    Insert rest/cafe breaks after every rest_after_n non-rest activities.
    Cap major (non-rest) activities at max_major.
    """
    if not activities:
        return []
    result = []
    count_since_rest = 0
    major_count = 0
    for a in activities:
        cat = a.get("category") or "sightseeing_general"
        if _is_rest_or_meal(cat):
            result.append(a)
            count_since_rest = 0
            continue
        major_count += 1
        if major_count > max_major:
            continue  # drop excess
        if count_since_rest >= rest_after_n:
            result.append({
                "title": "Free time",
                "category": "rest",
                "duration_minutes": random.randint(15, 25),
                "is_inserted_rest": True,
            })
            count_since_rest = 0
        result.append(a)
        count_since_rest += 1
    return result
