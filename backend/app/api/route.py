"""
Day route API: sequential routing between itinerary spots (no live location).
"""
from fastapi import APIRouter
from pydantic import BaseModel

from app.services.route_service import generate_day_route

router = APIRouter(prefix="/route", tags=["route"])


class ActivityPoint(BaseModel):
    lat: float
    lng: float
    title: str | None = None


class DayRouteRequest(BaseModel):
    activities: list[ActivityPoint]
    profile: str = "driving"  # driving | walking | cycling


@router.post("/day")
def get_day_route(body: DayRouteRequest):
    """
    Generate sequential route for a day's activities (1 → 2 → 3 → ...).
    Returns full polyline, total distance (km), total duration (min), and per-segment info.
    """
    activities = [{"lat": a.lat, "lng": a.lng, "title": a.title} for a in body.activities]
    profile = body.profile if body.profile in ("driving", "walking", "cycling") else "driving"
    return generate_day_route(activities, profile=profile)
