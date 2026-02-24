"""Pydantic schemas for smart time-aware itinerary."""
from pydantic import BaseModel, Field
from typing import Any


class SmartActivity(BaseModel):
    id: str
    title: str
    start_time: str
    end_time: str
    duration_minutes: int
    travel_time_minutes: int = 0
    buffer_minutes: int = 0
    category: str
    editable: bool = True
    alternatives_available: bool = True
    locked: bool = False
    why_chosen: str | None = None


class SmartDayPlan(BaseModel):
    day: int
    city: str
    fatigue_score: float
    activities: list[SmartActivity]


class SmartItineraryGenerateRequest(BaseModel):
    destination: str
    start_date: str
    end_date: str
    interests: list[str] = Field(default_factory=list)
    travel_style: str = "normal"
    user_profile: dict[str, Any] | None = None


class SmartItineraryRegenerateSlotRequest(BaseModel):
    day_plan: dict[str, Any]
    slot_index: int
    destination: str
    interests: list[str] = Field(default_factory=list)
    new_activity: dict[str, Any] | None = None


class SmartItineraryRegenerateDayRequest(BaseModel):
    day_plan: dict[str, Any]
    destination: str
    interests: list[str] = Field(default_factory=list)
    locked_activity_ids: list[str] = Field(default_factory=list)


class SmartAlternativesRequest(BaseModel):
    destination: str
    slot_start_time: str
    slot_duration_minutes: int
    current_activity_title: str
    interests: list[str] = Field(default_factory=list)
    existing_titles: list[str] = Field(default_factory=list)
