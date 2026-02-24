"""
Hotel search endpoint (Amadeus + mock). POST /book returns payment_required.
"""
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel
from app.schemas.hotel import HotelsResponse
from app.services.hotel_service import get_hotels_by_city, book_hotel_temp

router = APIRouter(prefix="/hotels", tags=["hotels"])


class HotelBookRequest(BaseModel):
    hotel_id: str
    hotel_name: str
    city_code: str
    checkin: str
    checkout: str
    guest_name: str
    email: str
    amount: float


@router.get("", response_model=HotelsResponse)
def hotels(
    city_code: str = Query(..., description="IATA city code (e.g. DEL, BLR) or city name"),
    limit: int = Query(50, ge=1, le=100),
):
    """Get hotel list. Returns 30–50+ results (Amadeus + mock fallback)."""
    return get_hotels_by_city(city_code, limit=limit, min_count=35)


@router.post("/book")
def hotel_book(body: HotelBookRequest):
    """Create temp booking. Returns payment_required, booking_temp_id. Confirm via POST /api/payment/process."""
    return book_hotel_temp(
        hotel_id=body.hotel_id,
        hotel_name=body.hotel_name,
        city_code=body.city_code,
        checkin=body.checkin,
        checkout=body.checkout,
        guest_name=body.guest_name,
        email=body.email,
        amount=body.amount,
    )
