"""
Flights API: POST /search, POST /book, POST /payment, GET /booking/{id}, GET /my-bookings.
Demo-safe: mock fallback when external API fails. Book returns payment_required; confirm via /payment.
"""
from datetime import date
from fastapi import APIRouter, HTTPException, Query
from app.schemas.flight import (
    FlightSearchRequest,
    FlightBookingRequest,
    FlightBookingResponse,
    FlightPaymentRequest,
)
from app.services.flight_service import search_flights, book_flight, process_payment, get_booking, get_my_bookings

router = APIRouter(prefix="/flights", tags=["flights"])


@router.get("")
def get_flights(
    from_code: str = Query(..., description="Origin e.g. DEL"),
    to_code: str = Query(..., description="Destination e.g. BOM"),
    date_param: date = Query(..., alias="date", description="Departure date"),
):
    """Legacy GET search. Returns same shape as POST /search for backward compatibility."""
    result = search_flights(from_city=from_code, to_city=to_code, travel_date=date_param, passengers=1)
    if not result.get("success"):
        return {"success": False, "flights": [], "error": result.get("error")}
    flights = result.get("flights", [])
    return {"success": True, "flights": flights, "error": None}


@router.post("/search")
def flights_search(body: FlightSearchRequest):
    """
    Search flights. Uses external API if configured; otherwise realistic mock.
    Returns list with id, airline, flight_number, departure_time, arrival_time, duration, price, available_seats.
    """
    result = search_flights(
        from_city=body.from_city,
        to_city=body.to_city,
        travel_date=body.date,
        passengers=body.passengers,
    )
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Search failed"))
    return {"success": True, "flights": result.get("flights", []), "error": None}


@router.post("/book")
def flights_book(body: FlightBookingRequest):
    """
    Create temporary booking. Returns status=payment_required, booking_temp_id, amount.
    Confirm by calling POST /flights/payment.
    """
    resp = book_flight(
        flight_id=body.flight_id,
        passenger_name=body.passenger_name,
        email=body.email,
        from_city=body.from_city or "",
        to_city=body.to_city or "",
        travel_date=body.date or "",
        flight_details=body.flight_details,
    )
    return resp


@router.post("/payment")
def flights_payment(body: FlightPaymentRequest):
    """
    Process payment for a temp booking. Simulates ~1.5s delay, 95% success.
    Returns status=confirmed, ticket_number, booking_id on success.
    """
    resp = process_payment(
        booking_temp_id=body.booking_temp_id,
        payment_method=body.payment_method,
        amount=body.amount,
    )
    if resp.get("status") == "failed":
        raise HTTPException(status_code=400, detail=resp.get("message", "Payment failed"))
    return resp


@router.get("/booking/{booking_id}")
def flights_get_booking(booking_id: str):
    """Return stored booking info by booking_id."""
    booking = get_booking(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


@router.get("/my-bookings")
def flights_my_bookings(email: str = Query(..., description="User email to fetch bookings")):
    """Return all flight bookings for the given user email."""
    bookings = get_my_bookings(email)
    return {"success": True, "bookings": bookings}
