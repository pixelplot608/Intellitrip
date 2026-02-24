"""
IntelliTrip - Central configuration.
Uses environment variables; defaults for local development.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings from env."""

    # App
    app_name: str = "IntelliTrip"
    debug: bool = False

    # Database (PostgreSQL; use SQLite for local dev if needed)
    database_url: str = "postgresql://postgres:postgres@localhost:5432/intellitrip"

    # Redis (optional)
    redis_url: str | None = None

    # JWT (set SECRET_KEY and ACCESS_TOKEN_EXPIRE_MINUTES in production)
    secret_key: str = "change-me-in-production-use-env"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # External APIs (set via .env — do NOT hardcode keys)
    open_meteo_base_url: str = "https://api.open-meteo.com/v1"
    amadeus_base_url: str = "https://test.api.amadeus.com"
    amadeus_client_id: str | None = None
    amadeus_client_secret: str | None = None
    # Alternative .env names (same keys): AMADEUS_API_KEY, AMADEUS_API_SECRET
    amadeus_api_key: str | None = None
    amadeus_api_secret: str | None = None
    skyscanner_api_key: str | None = None
    railway_api_key: str | None = None
    mapbox_token: str | None = None
    google_maps_api_key: str | None = None
    google_places_api_key: str | None = None  # GOOGLE_PLACES_API_KEY in .env

    # Payment (booking module)
    stripe_secret_key: str | None = None
    stripe_publishable_key: str | None = None
    razorpay_key_id: str | None = None
    razorpay_secret: str | None = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
