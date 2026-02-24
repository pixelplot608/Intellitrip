"""
Public transport API: real (from coords) and mock (from distance + place).
"""
from fastapi import APIRouter, Query

from app.services.transport_recommender import get_public_transport
from app.services.mock_transport import get_mock_transport

router = APIRouter(prefix="/transport", tags=["transport"])


@router.get("/public")
def get_public_transport_route(
    from_lat: float = Query(..., description="Origin latitude"),
    from_lng: float = Query(..., description="Origin longitude"),
    to_lat: float = Query(..., description="Destination latitude"),
    to_lng: float = Query(..., description="Destination longitude"),
):
    """GET /api/transport/public?from_lat=..&from_lng=..&to_lat=..&to_lng=.."""
    try:
        return get_public_transport(from_lat, from_lng, to_lat, to_lng)
    except Exception:
        return {"metro": {"available": False}, "bus": {"available": False}}


@router.get("/mock")
def get_mock_transport_route(
    distance: float = Query(..., ge=0, description="Distance in km"),
    place: str = Query("", description="Place or activity name"),
):
    """GET /api/transport/mock?distance=..&place=.. — smart mock transport when coords missing."""
    try:
        return get_mock_transport(distance, place or "Destination")
    except Exception:
        return {"metro": {"available": False}, "bus": {"available": False}}
