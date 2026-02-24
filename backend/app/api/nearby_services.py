from fastapi import APIRouter, Query

from app.schemas.nearby_services import NearbyServicesResponse
from app.services.overpass_service import fetch_nearby_services

router = APIRouter(prefix="/nearby-services", tags=["safety-map"])


@router.get("", response_model=NearbyServicesResponse)
def get_nearby_services(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
):
    """Get hospitals, clinics, and police stations within 5 km of (lat, lng) via OpenStreetMap Overpass."""
    return fetch_nearby_services(lat, lng)
