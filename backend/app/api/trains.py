"""Trains search and book. Book returns payment_required."""
from datetime import date
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel
from app.services.train_booking_service import search_trains, book_train_temp

router = APIRouter(prefix="/trains", tags=["trains"])


class TrainBookRequest(BaseModel):
    train_id: str
    train_name: str
    from_code: str
    to_code: str
    date: str
    guest_name: str
    email: str
    amount: float


@router.get("")
def get_trains(
    from_code: str = Query(..., description="Origin"),
    to_code: str = Query(..., description="Destination"),
    date_param: date = Query(..., alias="date", description="Travel date"),
):
    """Search trains. Returns 30–50 results."""
    return search_trains(from_code, to_code, date_param, min_count=35)


@router.post("/book")
def train_book(body: TrainBookRequest):
    """Create temp booking. Returns payment_required, booking_temp_id. Confirm via POST /api/payment/process."""
    return book_train_temp(
        train_id=body.train_id,
        train_name=body.train_name,
        from_code=body.from_code,
        to_code=body.to_code,
        travel_date=body.date,
        guest_name=body.guest_name,
        email=body.email,
        amount=body.amount,
    )
