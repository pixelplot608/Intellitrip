"""
Dynamic Weather Rerouting Engine.
Uses weather data to detect risk, replace/reschedule activities, and explain changes.
"""
from .weather_model import detect_weather_risk
from .weather_service import adjust_itinerary_for_weather

__all__ = ["detect_weather_risk", "adjust_itinerary_for_weather"]
