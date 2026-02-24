from pydantic import BaseModel


class WeatherQuery(BaseModel):
    lat: float
    lon: float
    days: int = 7


class WeatherResponse(BaseModel):
    latitude: float
    longitude: float
    timezone: str
    daily: dict  # time, temperature_2m_max, precipitation_sum, weathercode, etc.
    success: bool = True
