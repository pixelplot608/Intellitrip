"""Buses search and book. Book returns payment_required."""
from datetime import date
from fastapi import APIRouter, Query
from pydantic import BaseModel
from app.services.bus_booking_service import search_buses, book_bus_temp

router = APIRouter(prefix="/buses", tags=["buses"])


class BusBookRequest(BaseModel):
    bus_id: str
    operator: str
    from_place: str
    to_place: str
    date: str
    guest_name: str
    email: str
    amount: float


@router.get("")
def get_buses(
    from_place: str = Query(...),
    to_place: str = Query(...),
    date_param: date = Query(..., alias="date"),
):
    """Search buses. Returns 30–50 results."""
    return search_buses(from_place, to_place, date_param, min_count=35)


@router.post("/book")
def bus_book(body: BusBookRequest):
    """Create temp booking. Returns payment_required, booking_temp_id. Confirm via POST /api/payment/process."""
    return book_bus_temp(
        bus_id=body.bus_id,
        operator=body.operator,
        from_place=body.from_place,
        to_place=body.to_place,
        travel_date=body.date,
        guest_name=body.guest_name,
        email=body.email,
        amount=body.amount,
    )
