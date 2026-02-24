"""
Booking endpoints: hotel-book, flight-book, train-book, bus-book.
New routes only. Does not modify existing /api/hotels. Persists to bookings table.
"""
import json
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.booking import Booking
from app.schemas.booking import HotelBookRequest, FlightBookRequest, TrainBookRequest, BusBookRequest, BookResponse
from app.services.hotel_booking_service import book_hotel
from app.services.flight_booking_service import book_flight
from app.services.train_booking_service import book_train
from app.services.bus_booking_service import book_bus

router = APIRouter(tags=["booking"])


def _save_booking(db: Session, btype: str, provider: str, booking_ref: str, price: float, details: dict) -> None:
    db.add(Booking(type=btype, provider=provider, booking_ref=booking_ref, price=price, details_json=json.dumps(details), status="pending"))
    db.commit()


@router.post("/hotel-book", response_model=BookResponse)
def hotel_book(body: HotelBookRequest, db: Session = Depends(get_db)):
    result = book_hotel(
        hotel_id=body.hotel_id,
        checkin=body.checkin,
        checkout=body.checkout,
        guest_name=body.guest.name,
        guest_email=body.guest.email,
        guest_phone=body.guest.phone,
    )
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message", "Booking failed"))
    _save_booking(db, "hotel", result.get("details", {}).get("provider", "mock"), result["booking_ref"], result["price"], result.get("details") or {})
    return result


@router.post("/flight-book", response_model=BookResponse)
def flight_book(body: FlightBookRequest, db: Session = Depends(get_db)):
    result = book_flight(body.flight_id, body.from_code, body.to_code, body.date, body.guest.name, body.guest.email)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message", "Booking failed"))
    _save_booking(db, "flight", result.get("details", {}).get("provider", "mock"), result["booking_ref"], result["price"], result.get("details") or {})
    return result


@router.post("/train-book", response_model=BookResponse)
def train_book(body: TrainBookRequest, db: Session = Depends(get_db)):
    result = book_train(body.train_id, body.from_code, body.to_code, body.date, body.guest.name, body.guest.email)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message", "Booking failed"))
    _save_booking(db, "train", result.get("details", {}).get("provider", "mock"), result["booking_ref"], result["price"], result.get("details") or {})
    return result


@router.post("/bus-book", response_model=BookResponse)
def bus_book(body: BusBookRequest, db: Session = Depends(get_db)):
    result = book_bus(body.bus_id, body.from_place, body.to_place, body.date, body.guest.name, body.guest.email)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message", "Booking failed"))
    _save_booking(db, "bus", result.get("details", {}).get("provider", "mock"), result["booking_ref"], result["price"], result.get("details") or {})
    return result
