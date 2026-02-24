"""
Explainable AI layer for itinerary activities. Additive only.
Generates human-readable reasoning (time, crowd, weather, energy, interest) and one alternative per activity.
Uses existing data; lightweight rule-based. Does not modify planner or reorder.
"""
from __future__ import annotations
from typing import Any

# Energy classification (align with energy_scheduler)
_HIGH_KEYWORDS = ("trek", "beach", "fort", "sightseeing", "water sports", "monument", "temple", "park", "hill", "heritage", "outdoor")
_LOW_KEYWORDS = ("shopping", "cafe", "dinner", "lunch", "market", "relax", "evening", "break", "nightlife")


def _slot_start_hour(time_slot: str) -> int:
    """Parse time_slot '09:00-12:00' -> 9."""
    if not time_slot or "-" not in time_slot:
        return 10
    part = time_slot.strip().split("-")[0].strip()
    if len(part) >= 2 and part[:2].isdigit():
        return int(part[:2])
    if part and part[0].isdigit():
        return int(part[0])
    return 10


def _time_reasoning(hour: int) -> str:
    if hour < 12:
        return "Morning slot selected because weather is cooler and crowd is lower."
    if hour < 17:
        return "Afternoon allows more time to explore; good for moderate-paced activities."
    return "Evening slot is ideal for relaxed activities and avoiding midday heat."


def _crowd_level(score: float) -> str:
    if score < 40:
        return "low"
    if score < 66:
        return "medium"
    return "high"


def _crowd_reasoning(level: str, hour: int) -> str:
    if level == "low":
        return "This place is less crowded during this time compared to peak hours."
    if level == "medium":
        return "Moderate crowd expected; still a good time to visit."
    return "Peak hours; expect higher footfall. Consider early morning for a quieter experience next time."


def _weather_reasoning(forecast: dict | None) -> str:
    if not forecast:
        return "Weather data not available; suitable for general outdoor visit."
    precip = forecast.get("precipitation_sum")
    temp_max = forecast.get("temperature_2m_max")
    if precip is not None and float(precip) > 5.0:
        return "Rain possible; consider carrying an umbrella or choosing indoor backup."
    if temp_max is not None:
        t = float(temp_max)
        if t > 36:
            return "Hot day; this time slot helps avoid peak afternoon heat."
        if t < 18:
            return "Cool day; dress in layers for comfort."
    return "Weather is pleasant with low rain probability, suitable for outdoor visit."


def _energy_level(activity: dict) -> int:
    """0=low, 1=moderate, 2=high."""
    text = ((activity.get("notes") or "") + " " + (activity.get("activity") or "")).lower()
    if any(k in text for k in _LOW_KEYWORDS):
        return 0
    if any(k in text for k in _HIGH_KEYWORDS):
        return 2
    return 1


def _energy_fit_label(level: int) -> str:
    return ("low", "medium", "high")[level]


def _energy_reasoning(level: int, hour: int) -> str:
    if level == 2:
        return "This activity fits morning energy levels when travelers are most active."
    if level == 0:
        return "Low-energy activity placed in a relaxed slot; ideal for winding down."
    return "Moderate energy activity; fits well in this time window."


def _interest_reasoning(activity: dict, interests: list[str] | None) -> str:
    if not interests:
        return "Top-rated experience for this destination."
    act_text = (activity.get("activity") or "").lower()
    for i in interests:
        i_lower = str(i).strip().lower()
        if i_lower in act_text or (i_lower == "nature" and any(k in act_text for k in ("beach", "park", "hill", "garden", "waterfall", "trek"))):
            return f"Recommended because you selected '{i.strip()}' and this is a top match for your interest."
        if i_lower == "culture" and any(k in act_text for k in ("temple", "fort", "palace", "museum", "heritage")):
            return f"Recommended because you selected 'culture' and this is a key cultural spot."
        if i_lower == "beach" and any(k in act_text for k in ("beach", "water", "sunset")):
            return f"Recommended because you selected 'beach' and this fits your preference."
    return "Top-rated experience for this destination."


def _alternative_option(
    activity: dict,
    weather_forecast: dict | None,
    top_places: list[str],
) -> dict[str, str]:
    notes = (activity.get("notes") or "").lower()
    act = (activity.get("activity") or "").lower()
    precip = (weather_forecast or {}).get("precipitation_sum")
    has_rain_risk = precip is not None and float(precip) > 3.0
    is_outdoor = "outdoor" in notes or any(k in act for k in ("beach", "fort", "park", "sightseeing", "trek", "sunset"))

    if is_outdoor and (has_rain_risk or "outdoor" in notes):
        return {
            "option": "Museum or indoor heritage site",
            "reason": "Suggested in case of rain or if you prefer indoor options.",
        }
    if "lunch" in act or "break" in notes:
        return {
            "option": "Light cafe or local restaurant",
            "reason": "Alternative for a quicker bite or different cuisine.",
        }
    if "dinner" in act or "evening" in notes:
        return {
            "option": "Rooftop cafe or local market food",
            "reason": "Alternative for a different evening vibe.",
        }
    if top_places:
        other = next((p for p in top_places if p.lower() not in act), top_places[0] if top_places else "Local sightseeing")
        return {
            "option": other,
            "reason": "Alternative attraction if you want to swap or extend the day.",
        }
    return {
        "option": "Local market or cafe",
        "reason": "Alternative for a more relaxed or flexible option.",
    }


def enrich_activity(
    activity: dict,
    weather_forecast: dict | None = None,
    crowd_hourly_curve: list[float] | None = None,
    interests: list[str] | None = None,
    top_places: list[str] | None = None,
) -> dict[str, Any]:
    """
    Add explainable AI fields to one activity. Does not mutate the original.
    Returns dict with: explanation, crowd_level, energy_fit, alternative { option, reason }.
    """
    act = activity or {}
    time_slot = act.get("time_slot") or ""
    hour = _slot_start_hour(time_slot)

    # Crowd
    curve = crowd_hourly_curve or []
    score = curve[hour] if hour < len(curve) else 50.0
    crowd_level = _crowd_level(float(score))
    crowd_text = _crowd_reasoning(crowd_level, hour)

    # Energy
    energy_level = _energy_level(act)
    energy_fit = _energy_fit_label(energy_level)
    energy_text = _energy_reasoning(energy_level, hour)

    # Build single explanation
    time_text = _time_reasoning(hour)
    weather_text = _weather_reasoning(weather_forecast)
    interest_text = _interest_reasoning(act, interests)
    explanation = " ".join([time_text, crowd_text, weather_text, energy_text, interest_text])

    alternative = _alternative_option(act, weather_forecast, top_places or [])

    return {
        "explanation": explanation,
        "crowd_level": crowd_level,
        "energy_fit": energy_fit,
        "alternative": alternative,
    }
