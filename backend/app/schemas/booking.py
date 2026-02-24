"""Pydantic schemas for booking module (new only)."""
from datetime import date
from pydantic import BaseModel
from typing import Any


class GuestInfo(BaseModel):
    name: str
    email: str
    phone: str | None = None


class HotelBookRequest(BaseModel):
    hotel_id: str
    checkin: date
    checkout: date
    guest: GuestInfo


class FlightBookRequest(BaseModel):
    flight_id: str
    from_code: str
    to_code: str
    date: date
    guest: GuestInfo


class TrainBookRequest(BaseModel):
    train_id: str
    from_code: str
    to_code: str
    date: date
    guest: GuestInfo


class BusBookRequest(BaseModel):
    bus_id: str
    from_place: str
    to_place: str
    date: date
    guest: GuestInfo


class BookResponse(BaseModel):
    success: bool
    booking_ref: str | None = None
    price: float
    message: str
    details: dict[str, Any] | None = None


class ConfirmBookingRequest(BaseModel):
    booking_ref: str
    payment_id: str
    payment_provider: str
