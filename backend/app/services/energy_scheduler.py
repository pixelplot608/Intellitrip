"""
Energy-based scheduling: morning = high-energy, afternoon = moderate, evening = low-energy.
New layer only. Optional daily free hours. No refactor of planner.
"""
from __future__ import annotations

# Default slot order: morning -> afternoon -> evening (respect energy curve)
_DEFAULT_SLOTS = ["08:00-11:00", "11:00-13:00", "13:00-17:00", "17:00-20:00", "20:00+"]

_HIGH_KEYWORDS = ("trek", "beach", "fort", "sightseeing", "water sports", "monument", "temple", "park", "hill")
_LOW_KEYWORDS = ("shopping", "cafe", "dinner", "lunch", "market", "relax", "evening", "break")


def _energy_level(act: dict) -> int:
    """0 = low, 1 = moderate, 2 = high. Morning gets 2, evening gets 0."""
    notes = ((act or {}).get("notes") or "").lower()
    activity = ((act or {}).get("activity") or "").lower()
    text = notes + " " + activity
    if any(k in text for k in _LOW_KEYWORDS):
        return 0
    if any(k in text for k in _HIGH_KEYWORDS):
        return 2
    return 1


def apply_energy_schedule(
    activities: list[dict],
    free_hours_start: int | None = None,
    free_hours_end: int | None = None,
) -> tuple[list[dict], str]:
    """
    Reorder activities so high-energy are morning, low-energy evening.
    Optional free_hours_start/end (e.g. 9, 21) to respect daily window.
    Returns (scheduled_activities, explanation).
    """
    if not activities:
        return ([], "No activities to schedule.")

    # Sort by energy descending so high-energy get earlier slots
    with_energy = [(_energy_level(a), i, dict(a)) for i, a in enumerate(activities)]
    with_energy.sort(key=lambda x: (-x[0], x[1]))
    ordered = [a for _, _, a in with_energy]

    slots = _DEFAULT_SLOTS
    if free_hours_start is not None and free_hours_end is not None:
        slots = [f"{free_hours_start:02d}:00-{(free_hours_start+3):02d}:00", f"{(free_hours_start+3):02d}:00-{free_hours_end:02d}:00"]
        if len(ordered) > 2:
            slots = slots + [f"{free_hours_start+4:02d}:00-{free_hours_end:02d}:00"] * (len(ordered) - 2)

    for i in range(len(ordered)):
        ordered[i]["time_slot"] = slots[i] if i < len(slots) else (slots[-1] if slots else "")

    explanation = (
        "Activities scheduled by energy: high-energy (sightseeing, trek) in morning, "
        "moderate midday, low-energy (shopping, cafes) in evening."
    )
    if free_hours_start is not None and free_hours_end is not None:
        explanation += f" Within your free hours ({free_hours_start}:00–{free_hours_end}:00)."
    return (ordered, explanation)


def get_energy_schedule_for_day(activities: list[dict], free_hours: tuple[int, int] | None = None) -> dict:
    """Return scheduled activities and explanation for integration."""
    start, end = free_hours if free_hours else (None, None)
    scheduled, explanation = apply_energy_schedule(activities, start, end)
    return {"scheduled_activities": scheduled, "explanation": explanation}
