from datetime import date, datetime
from pydantic import BaseModel
from typing import Any


class ItineraryDay(BaseModel):
    day_number: int
    date: date
    activities: list[dict[str, Any]]
    weather_forecast: dict[str, Any] | None = None
    notes: str | None = None


class TripCreate(BaseModel):
    destination: str
    start_date: date
    end_date: date
    budget: float | None = None
    interests: list[str] | None = None


class TripResponse(BaseModel):
    id: int
    destination: str
    start_date: date
    end_date: date
    budget: float | None
    interests: list[str] | None
    status: str

    class Config:
        from_attributes = True


class ItineraryResponse(BaseModel):
    trip_id: int
    days: list[ItineraryDay]


# --- Full trip save/display (extended; does not change existing response structure) ---

class TripSaveRequest(BaseModel):
    """Payload when user accepts plan or updates trip."""
    trip_id: int | None = None
    trip_inputs: dict[str, Any]
    itinerary: list[dict[str, Any]]
    flights: list[dict[str, Any]] | None = None
    hotels: list[dict[str, Any]] | None = None
    trains: list[dict[str, Any]] | None = None
    buses: list[dict[str, Any]] | None = None
    status: str = "confirmed"


class TripFullResponse(BaseModel):
    """Full trip for Home/Dashboard/Detail view."""
    id: int
    user_id: int
    destination: str
    start_date: date
    end_date: date
    budget: float | None
    interests: list[str] | None
    status: str
    trip_inputs: dict[str, Any] | None
    itinerary_full: list[dict[str, Any]] | None
    flights: list[dict[str, Any]] | None
    hotels: list[dict[str, Any]] | None
    trains: list[dict[str, Any]] | None
    buses: list[dict[str, Any]] | None
    metro: list[dict[str, Any]] | None = None
    expenses: list[dict[str, Any]] | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


class TripMergeRequest(BaseModel):
    """Append booking to trip (e.g. after flight/hotel confirm)."""
    flights: list[dict[str, Any]] | None = None
    hotels: list[dict[str, Any]] | None = None
    trains: list[dict[str, Any]] | None = None
    buses: list[dict[str, Any]] | None = None
    metro: list[dict[str, Any]] | None = None
    expenses: list[dict[str, Any]] | None = None


class TripUpdateRequest(BaseModel):
    """Update latest trip (master plan auto-save). Partial; only provided fields are updated."""
    trip_inputs: dict[str, Any] | None = None
    itinerary: list[dict[str, Any]] | None = None
    flights: list[dict[str, Any]] | None = None
    hotels: list[dict[str, Any]] | None = None
    trains: list[dict[str, Any]] | None = None
    buses: list[dict[str, Any]] | None = None
    metro: list[dict[str, Any]] | None = None
    expenses: list[dict[str, Any]] | None = None
    status: str | None = None


class MasterTripResponse(BaseModel):
    """Unified master trip for Your Plans page."""
    trip_info: dict[str, Any]
    itinerary: list[dict[str, Any]] | None
    flights: list[dict[str, Any]] | None
    hotels: list[dict[str, Any]] | None
    trains: list[dict[str, Any]] | None
    buses: list[dict[str, Any]] | None
    metro: list[dict[str, Any]] | None
    expenses: list[dict[str, Any]] | None
    completion_percentage: float
    trip_status: str
