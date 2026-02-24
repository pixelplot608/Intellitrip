"""
Unified booking store: temp bookings (payment_required) and confirmed bookings.
All types: flight, hotel, train, bus.
Schema: booking_id, user_id, type, item_id, details (JSON), passenger_name, email,
        amount, payment_method, status, ticket_number, created_at.
"""
import random
from datetime import datetime
from typing import Any

# Temp: booking_temp_id -> { type, item_id, details, passenger_name, email, amount, user_id }
_TEMP: dict[str, dict[str, Any]] = {}
# Confirmed: booking_id -> full record
_BY_ID: dict[str, dict[str, Any]] = {}
# List for iteration (confirmed only)
_BOOKINGS: list[dict[str, Any]] = []


def create_temp_booking(
    booking_type: str,
    user_id: str,
    item_id: str,
    details: dict[str, Any],
    passenger_name: str,
    email: str,
    amount: float,
) -> str:
    """Create temp booking. Returns booking_temp_id."""
    temp_id = f"TMP{random.randint(10000, 99999)}"
    _TEMP[temp_id] = {
        "booking_type": booking_type,
        "item_id": item_id,
        "details": details,
        "passenger_name": passenger_name,
        "email": email,
        "amount": amount,
        "user_id": user_id,
    }
    return temp_id


def get_temp_booking(booking_temp_id: str) -> dict[str, Any] | None:
    return _TEMP.get(booking_temp_id)


def confirm_booking(
    booking_temp_id: str,
    payment_method: str,
    amount: float,
    ticket_number: str,
) -> dict[str, Any] | None:
    """Move temp to confirmed. Returns full booking record or None if temp invalid."""
    pending = _TEMP.pop(booking_temp_id, None)
    if not pending:
        return None
    now = datetime.utcnow()
    booking_id = f"BK-{now.strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
    record = {
        "booking_id": booking_id,
        "user_id": pending.get("user_id", ""),
        "type": pending["booking_type"],
        "item_id": pending["item_id"],
        "details": pending["details"],
        "passenger_name": pending["passenger_name"],
        "email": pending["email"],
        "amount": amount,
        "payment_method": payment_method,
        "status": "confirmed",
        "ticket_number": ticket_number,
        "created_at": now.isoformat(),
    }
    _BY_ID[booking_id] = record
    _BOOKINGS.append(record)
    return record


def get_booking_by_id(booking_id: str) -> dict[str, Any] | None:
    return _BY_ID.get(booking_id)


def get_all_bookings_by_user(email: str) -> list[dict[str, Any]]:
    """Return all confirmed bookings for the given user (by email)."""
    email_clean = (email or "").strip().lower()
    if not email_clean:
        return []
    return [b for b in _BOOKINGS if (b.get("email") or "").strip().lower() == email_clean]
