"""
Itinerary generation endpoint.
"""
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.itinerary import GenerateItineraryRequest, GenerateItineraryResponse
from app.services.itinerary_service import generate_itinerary
from app.models.user import User
from app.auth_core.security import get_current_user

router = APIRouter(tags=["itinerary"])


@router.post("/generate-itinerary", response_model=GenerateItineraryResponse)
def post_generate_itinerary(
    body: GenerateItineraryRequest,
    current_user: User = Depends(get_current_user),
):
    """Generate a day-wise, time-slotted itinerary with optional weather and hotel price."""
    result = generate_itinerary(
        destination=body.destination,
        start_date=body.start_date,
        end_date=body.end_date,
        budget=body.budget,
        interests=body.interests,
        num_travelers=body.num_travelers,
        travel_style=body.travel_style,
        include_weather=body.include_weather,
        include_hotel_prediction=body.include_hotel_prediction,
        simulation_mode=body.simulation_mode,
        user_profile=body.user_profile,
    )
    if result.get("error"):
        raise HTTPException(status_code=400, detail=result["error"])
    return result
