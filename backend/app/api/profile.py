"""
Profile API: GET /bookings — all confirmed user bookings (flight, hotel, train, bus).
Shows only confirmed bookings, not cart/temp.
"""
from fastapi import APIRouter, Query

from app.services.booking.booking_service import get_all_bookings_by_user

router = APIRouter(prefix="/profile", tags=["profile"])


def _to_profile_item(b: dict):
    """Normalize unified booking to profile card shape."""
    details = b.get("details") or {}
    t = b.get("type", "")
    name = details.get("airline") or details.get("name") or details.get("operator") or t.title()
    if t == "flight" and details.get("flight_number"):
        name = f"{name} {details.get('flight_number')}"
    date_val = details.get("date") or details.get("checkin") or (b.get("created_at") or "")[:10]
    return {
        "booking_id": b.get("booking_id"),
        "type": t,
        "name": name,
        "date": date_val,
        "ticket_number": b.get("ticket_number"),
        "status": b.get("status"),
        "amount": b.get("amount"),
        "passenger_name": b.get("passenger_name"),
        "email": b.get("email"),
        "details": details,
    }


@router.get("/bookings")
def profile_bookings(email: str = Query(..., description="User email to fetch all bookings")):
    """Return all confirmed bookings for the user, partitioned by type."""
    all_bookings = get_all_bookings_by_user(email)
    items = [_to_profile_item(b) for b in all_bookings]
    flights = [x for x in items if x["type"] == "flight"]
    hotels = [x for x in items if x["type"] == "hotel"]
    trains = [x for x in items if x["type"] == "train"]
    buses = [x for x in items if x["type"] == "bus"]
    return {
        "success": True,
        "bookings": items,
        "flights": flights,
        "hotels": hotels,
        "trains": trains,
        "buses": buses,
    }
