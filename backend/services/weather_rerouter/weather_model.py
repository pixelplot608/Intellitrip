"""Weather risk detection: rain, heat, storm, or clear. No external SDK."""
from __future__ import annotations


def detect_weather_risk(
    precip_mm: float,
    temperature: float,
    wind_speed: float,
) -> str:
    """
    Classify weather risk from precipitation, temperature, and wind.
    Returns one of "rain", "heat", "storm", "clear".
    """
    if precip_mm > 5:
        return "rain"
    if temperature > 38:
        return "heat"
    if wind_speed > 40:
        return "storm"
    return "clear"
