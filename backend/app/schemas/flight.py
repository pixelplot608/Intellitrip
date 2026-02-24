"""Pydantic schemas for flight search and booking."""
from datetime import date
from pydantic import BaseModel


class FlightSearchRequest(BaseModel):
    from_city: str
    to_city: str
    date: date
    passengers: int = 1


class FlightResult(BaseModel):
    id: str
    airline: str
    flight_number: str
    departure_time: str
    arrival_time: str
    duration: str
    price: float
    available_seats: int
    baggage: str = "15kg"
    refundable: bool = False
    meal: str = "Snack"


class FlightBookingRequest(BaseModel):
    flight_id: str
    passenger_name: str
    email: str
    from_city: str = ""
    to_city: str = ""
    date: str = ""
    flight_details: dict | None = None


class FlightDetailsInResponse(BaseModel):
    id: str
    airline: str
    flight_number: str
    departure_time: str
    arrival_time: str
    duration: str
    price: float
    from_city: str
    to_city: str
    date: str


class FlightBookingResponse(BaseModel):
    booking_id: str | None = None
    status: str
    ticket_number: str | None = None
    message: str
    flight_details: FlightDetailsInResponse | None = None
    # When status is payment_required:
    booking_temp_id: str | None = None
    amount: float | None = None


class FlightPaymentRequest(BaseModel):
    booking_temp_id: str
    payment_method: str  # UPI | CARD | GPAY
    amount: float
