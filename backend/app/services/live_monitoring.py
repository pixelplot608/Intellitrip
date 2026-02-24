"""
Live monitoring engine. New module only; does not refactor planner.
Monitors weather, traffic, crowd; threshold exceeded → alert + alternative + explanation.
Marked as "Live Simulation Mode".
"""
from __future__ import annotations
from datetime import date


MODE_LABEL = "Live Simulation Mode"

# Thresholds (simulation)
WEATHER_RAIN_MM_THRESHOLD = 10.0
WEATHER_COLD_MAX_THRESHOLD = 15.0
WEATHER_HOT_MAX_THRESHOLD = 38.0
TRAFFIC_PEAK_HOURS = (8, 10, 17, 19)  # start morning, end morning, start eve, end eve
CROWD_SCORE_THRESHOLD = 75


def _check_weather(weather_forecast: dict | None) -> list[dict]:
    """Generate alerts if precipitation or extreme temps exceed thresholds."""
    alerts = []
    if not weather_forecast:
        return alerts
    precip = weather_forecast.get("precipitation_sum")
    max_t = weather_forecast.get("temperature_2m_max")
    min_t = weather_forecast.get("temperature_2m_min")
    d = weather_forecast.get("date", "")

    if precip is not None and float(precip) >= WEATHER_RAIN_MM_THRESHOLD:
        alerts.append({
            "type": "weather",
            "metric": "precipitation",
            "value": float(precip),
            "threshold": WEATHER_RAIN_MM_THRESHOLD,
            "message": f"Heavy rain expected ({precip} mm) on {d}.",
            "alternative": "Move outdoor activities to indoor alternatives or earlier/later in the day.",
            "explanation": "Precipitation exceeds comfortable outdoor activity threshold.",
        })
    if max_t is not None:
        if float(max_t) <= WEATHER_COLD_MAX_THRESHOLD:
            alerts.append({
                "type": "weather",
                "metric": "temperature",
                "value": float(max_t),
                "threshold": WEATHER_COLD_MAX_THRESHOLD,
                "message": f"Cold day expected (max {max_t}°C) on {d}.",
                "alternative": "Dress in layers; prefer indoor or sheltered activities.",
                "explanation": "Low max temperature may affect comfort outdoors.",
            })
        elif float(max_t) >= WEATHER_HOT_MAX_THRESHOLD:
            alerts.append({
                "type": "weather",
                "metric": "temperature",
                "value": float(max_t),
                "threshold": WEATHER_HOT_MAX_THRESHOLD,
                "message": f"Very hot day expected (max {max_t}°C) on {d}.",
                "alternative": "Plan activities for early morning or evening; stay hydrated.",
                "explanation": "High temperature may cause discomfort; avoid midday sun.",
            })
    return alerts


def _check_traffic(slot_start_hour: int) -> dict | None:
    """Alert if slot falls in peak traffic."""
    if not (TRAFFIC_PEAK_HOURS[0] <= slot_start_hour <= TRAFFIC_PEAK_HOURS[1] or
            TRAFFIC_PEAK_HOURS[2] <= slot_start_hour <= TRAFFIC_PEAK_HOURS[3]):
        return None
    return {
        "type": "traffic",
        "metric": "peak_hour",
        "value": slot_start_hour,
        "message": f"Peak traffic hour ({slot_start_hour}:00). Expect delays.",
        "alternative": "Shift activities by 1–2 hours to avoid peak (e.g. start after 10:00 or before 17:00).",
        "explanation": "Travel during peak hours increases journey time and congestion.",
    }


def _check_crowd(crowd_score: float | None, day: str) -> dict | None:
    """Alert if crowd score exceeds threshold."""
    if crowd_score is None or float(crowd_score) < CROWD_SCORE_THRESHOLD:
        return None
    return {
        "type": "crowd",
        "metric": "crowd_score",
        "value": float(crowd_score),
        "threshold": CROWD_SCORE_THRESHOLD,
        "message": f"High crowd expected (score {crowd_score:.0f}) on {day}.",
        "alternative": "Visit popular spots early morning (6–9) or book skip-the-line where available.",
        "explanation": "Crowd levels above threshold may mean longer waits and busier venues.",
    }


def run_live_monitoring(
    days_with_weather: list[dict] | None = None,
    traffic_hours_used: list[int] | None = None,
    crowd_by_day: list[dict] | None = None,
) -> dict:
    """
    Run monitoring for weather, traffic, and crowd. If any threshold exceeded, add alert
    with alternative and explanation. Result is marked as Live Simulation Mode.
    """
    alerts = []
    # Weather: one forecast per day
    if days_with_weather:
        for day_obj in days_with_weather:
            w = day_obj.get("weather_forecast") if isinstance(day_obj, dict) else None
            alerts.extend(_check_weather(w))

    # Traffic: hours when activities start
    if traffic_hours_used:
        seen_traffic = set()
        for h in traffic_hours_used:
            if h in seen_traffic:
                continue
            a = _check_traffic(h)
            if a:
                alerts.append(a)
                seen_traffic.add(h)

    # Crowd: one score per day (e.g. from get_crowd_for_date or daily max)
    if crowd_by_day:
        for item in crowd_by_day:
            if isinstance(item, dict):
                score = item.get("min_crowd_score") or item.get("crowd_score") or item.get("max_score")
                day_label = item.get("date") or item.get("day", "")
            else:
                continue
            a = _check_crowd(score, str(day_label))
            if a:
                alerts.append(a)

    explanation = (
        "Live monitoring checks weather (rain, extreme temps), traffic (peak hours), and crowd levels. "
        "Alerts suggest alternatives when thresholds are exceeded. "
        "This is a simulation and does not use real-time paid APIs."
    )
    if not alerts:
        explanation += " No thresholds exceeded for this itinerary."

    return {
        "mode": MODE_LABEL,
        "alerts": alerts,
        "alternatives": [a.get("alternative") for a in alerts if a.get("alternative")],
        "explanation": explanation,
    }
