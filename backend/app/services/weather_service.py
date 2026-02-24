"""
Open-Meteo Weather API integration.
No API key required. Handles errors and returns normalized data.
"""
import httpx
from app.config import get_settings


def get_weather(lat: float, lon: float, days: int = 7) -> dict:
    """
    Fetch daily weather forecast for a location.
    Returns normalized structure or error dict.
    """
    settings = get_settings()
    url = f"{settings.open_meteo_base_url}/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
        "timezone": "auto",
        "forecast_days": min(max(days, 1), 16),
    }
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPError as e:
        return {
            "success": False,
            "error": str(e),
            "latitude": lat,
            "longitude": lon,
            "daily": {},
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "latitude": lat,
            "longitude": lon,
            "daily": {},
        }

    return {
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "timezone": data.get("timezone", "UTC"),
        "daily": data.get("daily", {}),
        "success": True,
    }
