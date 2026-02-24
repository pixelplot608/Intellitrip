from fastapi import APIRouter, Query
from app.schemas.weather import WeatherResponse
from app.services.weather_service import get_weather

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("", response_model=WeatherResponse)
def weather(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    days: int = Query(7, ge=1, le=16),
):
    """Get weather forecast for a location (Open-Meteo)."""
    result = get_weather(lat, lon, days)
    return result
