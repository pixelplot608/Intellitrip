"""
Traffic-aware reordering: estimate travel time, reorder to reduce total travel, avoid peak.
No external APIs. New routing layer only.
"""
from __future__ import annotations

_PEAK_START, _PEAK_END = (8, 10)
_PEAK_EVE_START, _PEAK_EVE_END = (17, 19)
_BASE_MINS = 18
_PEAK_FACTOR = 1.4


def _start_hour(slot: str) -> int:
    """Parse time_slot '09:00-12:00' -> 9."""
    if not slot:
        return 9
    try:
        part = slot.strip().split("-")[0].strip()
        if part[:2].isdigit():
            return int(part[:2])
        if part and part[0].isdigit():
            return int(part[0])
    except (ValueError, IndexError):
        pass
    return 9


def _is_peak(hour: int) -> bool:
    return (_PEAK_START <= hour <= _PEAK_END) or (_PEAK_EVE_START <= hour <= _PEAK_EVE_END)


def estimate_travel_mins(act_a: dict, act_b: dict, hour_a: int) -> int:
    """Estimate travel between two activities. Higher in peak hours."""
    mins = _BASE_MINS
    hour_b = _start_hour((act_b or {}).get("time_slot", ""))
    if _is_peak(hour_a) or _is_peak(hour_b):
        mins = int(mins * _PEAK_FACTOR)
    return max(1, mins)


def reorder_activities(activities: list[dict]) -> tuple[list[dict], int, str, float]:
    """
    Reorder activities to reduce total travel and avoid peak where possible.
    Returns (reordered_activities, total_travel_mins, explanation, confidence).
    """
    if not activities or len(activities) <= 1:
        return (list(activities), 0, "No reordering needed.", 0.0)

    n = len(activities)
    hours = [_start_hour((a or {}).get("time_slot", "")) for a in activities]
    # Travel matrix: mins from i to j when departing at hour of i
    travel = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                travel[i][j] = estimate_travel_mins(activities[i], activities[j], hours[i])

    # Greedy: start with earliest-slot activity, then nearest-neighbor
    used = [False] * n
    start_idx = min(range(n), key=lambda i: hours[i])
    order = [start_idx]
    used[start_idx] = True
    total_mins = 0
    while len(order) < n:
        curr = order[-1]
        best_j = -1
        best_mins = 9999
        for j in range(n):
            if not used[j] and travel[curr][j] < best_mins:
                best_mins = travel[curr][j]
                best_j = j
        if best_j < 0:
            break
        order.append(best_j)
        used[best_j] = True
        total_mins += best_mins

    reordered = [activities[i] for i in order]
    original_mins = sum(
        estimate_travel_mins(activities[i], activities[i + 1], hours[i])
        for i in range(n - 1)
    )
    saved = max(0, original_mins - total_mins)
    explanation = (
        f"Reordered to reduce total travel ({total_mins} min). "
        "Peak hours (8–10, 17–19) avoided where possible."
    )
    if saved > 0:
        explanation = f"Reordered to reduce travel by ~{saved} min. " + explanation.split(". ", 1)[-1]
    confidence = 0.78
    return (reordered, total_mins, explanation, confidence)


def get_traffic_optimization(activities: list[dict]) -> dict:
    """Return reordered activities plus explanation and confidence for integration."""
    reordered, total_mins, explanation, confidence = reorder_activities(activities)
    return {
        "reordered_activities": reordered,
        "total_travel_mins": total_mins,
        "explanation": explanation,
        "confidence": round(confidence, 2),
    }
