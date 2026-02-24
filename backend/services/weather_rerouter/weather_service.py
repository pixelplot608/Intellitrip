"""
Weather rerouting service: adjust itinerary by risk, use explain_decision for reasoning.
"""
from __future__ import annotations
from copy import deepcopy

from .weather_model import detect_weather_risk

try:
    from backend.explainability.explain import explain_decision
except ImportError:
    from explainability.explain import explain_decision

# Outdoor place type / keyword -> indoor alternative
INDOOR_ALTERNATIVES = {
    "park": "museum",
    "beach": "mall",
    "trek": "aquarium",
    "outdoor": "cafe",
}


def _get_indoor_alternative(place: str, activity_type: str) -> str:
    """Map outdoor place/type to indoor alternative."""
    key = (place or "").strip().lower()
    for k, v in INDOOR_ALTERNATIVES.items():
        if k in key or k == activity_type.lower():
            return v
    return INDOOR_ALTERNATIVES.get("outdoor", "cafe")


def adjust_itinerary_for_weather(itinerary: list, weather_data: dict) -> dict:
    """
    Adjust itinerary based on weather risk. Replaces outdoor with indoor (rain),
    moves outdoor to morning/evening (heat), or suggests reschedule (storm).

    itinerary: list of items with place, type ("indoor"|"outdoor"), day.
    weather_data: dict with precip_mm, temperature, wind_speed (or risk).

    Returns: updated_itinerary, changes, risk, explanation, confidence.
    """
    precip = float(weather_data.get("precip_mm", 0) or 0)
    temp = float(weather_data.get("temperature", 25) or 25)
    wind = float(weather_data.get("wind_speed", 0) or 0)
    risk = weather_data.get("risk") or detect_weather_risk(precip, temp, wind)

    updated = deepcopy(itinerary)
    changes = []

    for item in updated:
        place = item.get("place", "")
        typ = (item.get("type") or "outdoor").strip().lower()
        day = item.get("day", 0)
        if typ != "outdoor":
            continue
        if risk == "rain":
            alt = _get_indoor_alternative(place, typ)
            old_place = item.get("place", "Outdoor")
            item["place"] = alt
            item["type"] = "indoor"
            item["_original_place"] = old_place
            changes.append(f"Moved {old_place} → {alt}")
        elif risk == "heat":
            item["_slot"] = "morning_or_evening"
            item["_note"] = "Moved to morning/evening due to heat"
            changes.append(f"Moved {place} to morning/evening")
        elif risk == "storm":
            item["_reschedule"] = True
            item["_note"] = "Suggest reschedule to another day"
            changes.append(f"Suggest reschedule {place} to another day")

    factors = {"precip_mm": precip, "temperature": temp, "wind_speed": wind, "risk": risk}
    pred = 1.0 if risk != "clear" else 0.0
    xai = explain_decision(prediction=pred, model_type="weather", features_used=factors, baseline=None)
    if risk == "rain":
        explanation = "Park visit moved due to rain risk. Indoor alternatives recommended."
    elif risk == "heat":
        explanation = "Outdoor activities moved to morning/evening due to heat."
    elif risk == "storm":
        explanation = "Storm risk detected. Rescheduling to another day recommended."
    else:
        explanation = xai["explanation"]
    confidence = round(xai["confidence"], 2)

    return {
        "updated_itinerary": updated,
        "changes": changes,
        "risk": risk,
        "explanation": explanation,
        "confidence": confidence,
    }
