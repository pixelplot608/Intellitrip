"""
Common payment simulation: 2s delay, 90–95% success.
Uses booking_service for temp lookup and confirm.
"""
import random
import time
from typing import Any

from app.services.booking.booking_service import (
    get_temp_booking,
    confirm_booking,
)


def process_payment(
    booking_temp_id: str,
    payment_method: str,
    amount: float,
) -> dict[str, Any]:
    """
    Simulate payment. Returns { status: "confirmed", booking_id, ticket_number, ... } or
    { status: "failed", message: "..." }.
    """
    pending = get_temp_booking(booking_temp_id)
    if not pending:
        return {"status": "failed", "message": "Invalid or expired booking session"}
    time.sleep(2.0)
    if random.random() > 0.93:  # ~93% success
        return {"status": "failed", "message": "Payment declined. Please try again."}
    ticket_number = f"TK{random.randint(100000, 999999)}"
    record = confirm_booking(booking_temp_id, payment_method, amount, ticket_number)
    if not record:
        return {"status": "failed", "message": "Booking session expired"}
    return {
        "status": "confirmed",
        "booking_id": record["booking_id"],
        "ticket_number": record["ticket_number"],
        "message": "Payment successful",
        "passenger_name": record["passenger_name"],
        "email": record["email"],
        "payment_method": record["payment_method"],
        "amount": record["amount"],
        "type": record["type"],
        "details": record["details"],
    }
