"""
Time-aware scheduling: travel time, parking, entry/queue buffer, human slack.
Total slot = activity_duration + travel_time + buffer_time.
"""
from __future__ import annotations

import random
from typing import Any

# Distance (km) → (min_travel_min, max_travel_min). Urban traffic factor applied separately.
DISTANCE_BANDS = [
    (0, 2, 10, 15),
    (2, 8, 15, 30),
    (8, 20, 30, 60),
]

# Traffic level 0–1 → multiplier for travel time
def _travel_multiplier(traffic_level: float) -> float:
    if traffic_level < 0.3:
        return 1.0
    if traffic_level < 0.6:
        return 1.25
    return 1.5


def get_travel_minutes(distance_km: float, traffic_level: float = 0.4) -> int:
    """
    Compute travel time between two places.
    distance_km: straight-line or road approx.
    traffic_level: 0 (low) to 1 (high).
    """
    if distance_km < 0:
        distance_km = 0
    mult = _travel_multiplier(traffic_level)
    for lo, hi, t_lo, t_hi in DISTANCE_BANDS:
        if lo <= distance_km < hi:
            base = (t_lo + t_hi) // 2
            return max(5, int(base * mult))
    return min(90, int(45 * mult))  # >20 km cap at ~90 min


def get_parking_minutes(urban: bool = True) -> int:
    """Parking buffer: 5–15 min urban."""
    return random.randint(8, 15) if urban else random.randint(3, 8)


def get_entry_buffer_minutes(crowd_level: str = "medium") -> int:
    """Entry/queue buffer: 5–20 min based on crowd."""
    if crowd_level == "high":
        return random.randint(12, 20)
    if crowd_level == "low":
        return random.randint(5, 8)
    return random.randint(8, 15)


def _parse_time_to_minutes(t: str) -> int:
    """'09:30' -> 9*60+30."""
    if not t or ":" not in t:
        return 9 * 60
    parts = t.strip().split(":")
    h = int(parts[0]) if parts[0].isdigit() else 9
    m = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
    return h * 60 + m


def _minutes_to_time(m: int) -> str:
    """Minutes since midnight -> 'HH:MM'."""
    h = (m // 60) % 24
    mi = m % 60
    return f"{h:02d}:{mi:02d}"


def build_timed_slots(
    activities: list[dict[str, Any]],
    start_time_str: str = "09:00",
    end_time_str: str = "21:00",
    distances_km: list[float] | None = None,
    traffic_level: float = 0.4,
    crowd_levels: list[str] | None = None,
) -> list[dict[str, Any]]:
    """
    Build time-accurate slots: each activity gets start_time, end_time,
    duration_minutes, travel_time_minutes, buffer_minutes.
    activities: list of { title, duration_minutes (optional), category (optional) }.
    If duration_minutes not present, caller should have set it via duration_heuristics.
    distances_km[i] = distance from activity[i-1] to activity[i]; distances_km[0] = 0.
    """
    if not activities:
        return []
    start_min = _parse_time_to_minutes(start_time_str)
    end_min = _parse_time_to_minutes(end_time_str)
    distances_km = distances_km or [0.0] * len(activities)
    crowd_levels = crowd_levels or ["medium"] * len(activities)
    out = []
    current_min = start_min
    for i, act in enumerate(activities):
        duration = act.get("duration_minutes") or 60
        travel_km = distances_km[i] if i < len(distances_km) else 0.0
        travel_min = get_travel_minutes(travel_km, traffic_level) if i > 0 else 0
        crowd = crowd_levels[i] if i < len(crowd_levels) else "medium"
        buffer_min = get_entry_buffer_minutes(crowd)
        if act.get("category", "").lower() in ("breakfast", "lunch", "dinner", "rest", "cafe_break"):
            buffer_min = min(buffer_min, 5)  # less buffer for meals/rest
        slot_total = duration + travel_min + buffer_min
        if current_min + slot_total > end_min:
            slot_total = max(duration, end_min - current_min)
            buffer_min = min(buffer_min, max(0, slot_total - duration - travel_min))
        start_str = _minutes_to_time(current_min)
        end_min_val = current_min + slot_total
        end_str = _minutes_to_time(end_min_val)
        out.append({
            **act,
            "start_time": start_str,
            "end_time": end_str,
            "duration_minutes": duration,
            "travel_time_minutes": travel_min,
            "buffer_minutes": buffer_min,
        })
        current_min = end_min_val
        # Human slack: add 5–10 min between activities (breathable)
        if i < len(activities) - 1:
            current_min += random.randint(5, 10)
    return out
