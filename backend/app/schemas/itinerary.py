from datetime import date
from pydantic import BaseModel, Field, field_validator
from typing import Any, Literal


class ActivitySlot(BaseModel):
    time_slot: str
    activity: str
    location: str
    notes: str | None = None
    explanation: str | None = None
    crowd_level: str | None = None
    energy_fit: str | None = None
    alternative: dict[str, Any] | None = None


class DayForecast(BaseModel):
    date: str | None = None
    temperature_2m_max: float | None = None
    temperature_2m_min: float | None = None
    precipitation_sum: float | None = None
    weathercode: int | None = None


class ItineraryDayOut(BaseModel):
    day_number: int
    date: str
    activities: list[ActivitySlot]
    weather_forecast: dict[str, Any] | None = None
    notes: str | None = None


class GenerateItineraryRequest(BaseModel):
    destination: str
    start_date: date
    end_date: date
    budget: float = Field(..., gt=0, description="Budget in INR, required")
    interests: list[str] = Field(..., min_length=1, description="At least one interest required")
    num_travelers: int = Field(1, ge=1, le=20, description="Number of travelers")
    travel_style: Literal["budget", "normal", "premium"] = Field(
        "normal", description="Budget / normal / premium"
    )
    include_weather: bool = True
    include_hotel_prediction: bool = True
    simulation_mode: bool = False
    user_profile: dict[str, Any] | None = None

    @field_validator("interests", mode="before")
    @classmethod
    def normalize_interests(cls, v: Any) -> list[str]:
        if not v:
            raise ValueError("At least one interest required")
        if isinstance(v, str):
            v = [s.strip() for s in v.split(",") if s and s.strip()]
        else:
            v = [str(x).strip() for x in v if str(x).strip()]
        if not v:
            raise ValueError("At least one interest required")
        return v


class CostBreakdown(BaseModel):
    transport: float = 0
    stay: float = 0
    food: float = 0
    local: float = 0
    total: float = 0
    total_estimated: float = 0  # legacy alias


class UiChanges(BaseModel):
    """Structured data for frontend: budget status, suggestions, cost breakdown, show_itinerary."""
    budget_status: Literal["feasible", "tight", "not_practical"]
    estimated_cost: float = 0
    suggested_budget: float | None = None
    adjusted_days: int | None = None
    adjusted_travelers: int | None = None
    alternative_destination: str | None = None
    alternative_destination_key: str | None = None  # backend key for frontend to apply
    cost_breakdown: CostBreakdown = Field(default_factory=lambda: CostBreakdown())
    warning_message: str = ""
    message_for_user: str = ""  # legacy alias
    suggestions: list[str] | None = None
    show_itinerary: bool = True  # false when not_practical — frontend must hide itinerary


class GenerateItineraryResponse(BaseModel):
    status: Literal["feasible", "tight", "not_practical"] | None = None
    message: str | None = None
    estimated_cost: float | None = None
    suggestions: list[str] | None = None
    destination: str
    description: str | None = None
    start_date: str
    end_date: str
    days: list[ItineraryDayOut]
    budget: float | None = None
    interests: list[str] | None = None
    estimated_hotel_price: float | None = None
    original_plan: list[ItineraryDayOut] | None = None
    optimized_plan: list[ItineraryDayOut] | None = None
    changes: list[str] | None = None
    changes_structured: list[dict[str, Any]] | None = None
    risk_score: int | None = None
    explanation: str | None = None
    crowd: dict[str, Any] | None = None
    traffic_optimization: dict[str, Any] | None = None
    transport_options: dict[str, Any] | None = None
    live_monitoring: dict[str, Any] | None = None
    simulation: dict[str, Any] | None = None
    ui_changes: UiChanges | None = None
    savings_tips: list[str] | None = None


class CheckFeasibilityRequest(BaseModel):
    """Request for standalone feasibility check (no itinerary generation)."""
    destination: str
    num_days: int = Field(..., ge=1, le=30)
    num_travelers: int = Field(1, ge=1, le=20)
    total_budget: float = Field(..., gt=0)
    travel_style: Literal["budget", "normal", "premium"] = "normal"
    user_profile: dict[str, Any] | None = None


class CheckFeasibilityResponse(BaseModel):
    """Feasibility result: status, estimated_minimum_cost, cost_breakdown, recovery options."""
    status: Literal["feasible", "tight", "not_practical"]
    estimated_minimum_cost: float
    cost_breakdown: CostBreakdown
    message_for_user: str = ""
    suggested_budget: float | None = None
    adjusted_days: int | None = None
    adjusted_travelers: int | None = None
    alternative_destination: str | None = None
    alternative_destination_key: str | None = None
    suggestions: list[str] | None = None
    show_itinerary: bool = True
