"""
Dynamic Itinerary Adjustment: adjust plan based on weather, delays, or price spikes.
E.g. if weather = rain → shift outdoor activities; if flight delayed → reschedule day.
"""
from copy import deepcopy
from typing import Any


def _norm(val: Any) -> str:
    """Normalize for comparison: treat None/empty/whitespace as equivalent."""
    if val is None:
        return ""
    s = str(val).strip()
    return s


def _compute_risk_and_changes(
    original_days: list[dict],
    optimized_days: list[dict],
    weather_by_day: dict[str, Any] | None,
) -> tuple[list[str], int, str, list[dict]]:
    """
    Compare original vs optimized; return only real differences.
    Returns: (changes_summary, risk_score, explanation, structured_changes).
    Identical entries are omitted from the change list.
    """
    changes: list[str] = []
    structured_changes: list[dict] = []
    risk = 0
    compare_fields = ("activity", "notes", "time_slot", "location")
    for i, (orig, opt) in enumerate(zip(original_days, optimized_days)):
        o_acts = orig.get("activities") or []
        n_acts = opt.get("activities") or []
        forecast = opt.get("weather_forecast") or {}
        precip = forecast.get("precipitation_sum") or 0
        temp_max = forecast.get("temperature_2m_max")
        if precip is not None and float(precip) > 2.0:
            risk += 25
        if temp_max is not None and float(temp_max) > 35:
            risk += 15
        for j in range(max(len(o_acts), len(n_acts))):
            oa = o_acts[j] if j < len(o_acts) else {}
            na = n_acts[j] if j < len(n_acts) else {}
            if not isinstance(oa, dict):
                oa = {}
            if not isinstance(na, dict):
                na = {}
            day_num = i + 1
            for field in compare_fields:
                old_v = _norm(oa.get(field))
                new_v = _norm(na.get(field))
                if old_v == new_v:
                    continue
                structured_changes.append({
                    "day_number": day_num,
                    "slot_index": j,
                    "field": field,
                    "old_value": old_v or None,
                    "new_value": new_v or None,
                })
                if field == "activity":
                    changes.append(f"Day {day_num}: {old_v or 'Activity'} → {new_v or '(empty)'}")
                elif field == "notes":
                    changes.append(f"Day {day_num} slot {j + 1}: note '{old_v}' → '{new_v}'")
                elif field == "time_slot":
                    changes.append(f"Day {day_num} slot {j + 1}: time {old_v} → {new_v}")
                elif field == "location":
                    changes.append(f"Day {day_num} slot {j + 1}: location updated")
    risk = min(100, risk)
    if changes:
        explanation = "Plan adjusted for weather. " + "; ".join(changes[:5])
        if len(changes) > 5:
            explanation += f" (+{len(changes) - 5} more)"
    elif risk > 0:
        explanation = "Weather risk detected; outdoor activities may have backup options."
    else:
        explanation = "No changes needed; plan is optimal for forecast."
    return changes, risk, explanation, structured_changes


def adjust_itinerary_for_weather(days: list[dict]) -> list[dict]:
    """
    If a day has significant precipitation, mark outdoor slots for swap or indoor alternatives.
    Modifies activities in place where weather_forecast indicates rain; adds adjustment note.
    """
    adjusted = []
    for day in days:
        day_copy = {**day, "activities": [dict(a) for a in day["activities"]]}
        if not day_copy.get("activities"):
            adjusted.append(day_copy)
            continue
        forecast = day.get("weather_forecast") or {}
        precip = forecast.get("precipitation_sum") or 0
        if precip and float(precip) > 2.0:  # meaningful rain
            for act in day_copy["activities"]:
                if isinstance(act, dict) and act.get("notes") == "outdoor":
                    act["notes"] = "outdoor — consider indoor backup if rain"
                    act["activity"] = act.get("activity", "") + " (rain backup: indoor option)"
        adjusted.append(day_copy)
    return adjusted


def suggest_alternate_date_for_price(
    current_price: float,
    suggested_price: float,
    suggested_month: int,
    suggested_year: int,
) -> dict[str, Any]:
    """Suggest traveling in a cheaper month if price spike detected."""
    if suggested_price >= current_price:
        return {"suggest_change": False, "message": "Current timing is competitive."}
    return {
        "suggest_change": True,
        "message": f"Consider {suggested_month}/{suggested_year} for lower price (est. ₹{suggested_price:.0f} vs ₹{current_price:.0f}).",
        "suggested_month": suggested_month,
        "suggested_year": suggested_year,
        "estimated_price": suggested_price,
    }
