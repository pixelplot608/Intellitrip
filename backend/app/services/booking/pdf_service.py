"""
Generate ticket PDF using reportlab: logo, booking ID, type, name, passenger, date, amount, payment method, ticket number, QR-like code.
"""
from io import BytesIO
from typing import Any

from app.services.booking.booking_service import get_booking_by_id

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


def _get_display_name(record: dict[str, Any]) -> str:
    """Display name by type from details."""
    t = record.get("type", "")
    details = record.get("details") or {}
    if t == "flight":
        return f"{details.get('airline', 'Flight')} {details.get('flight_number', '')}".strip()
    if t == "hotel":
        return details.get("name", "Hotel")
    if t == "train":
        return details.get("name", "Train")
    if t == "bus":
        return details.get("operator", "Bus")
    return "Booking"


def _get_date_display(record: dict[str, Any]) -> str:
    details = record.get("details") or {}
    return details.get("date") or details.get("checkin") or record.get("created_at", "")[:10] or "—"


def generate_ticket_pdf(booking_id: str) -> bytes | None:
    """Generate PDF ticket for booking. Returns PDF bytes or None if booking not found / reportlab missing."""
    if not REPORTLAB_AVAILABLE:
        return None
    record = get_booking_by_id(booking_id)
    if not record:
        return None
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = height - 60

    # Logo / Title
    c.setFont("Helvetica-Bold", 22)
    c.drawString(50, y, "IntelliTrip")
    y -= 40

    c.setFont("Helvetica", 10)
    c.drawString(50, y, "—" * 40)
    y -= 25

    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "BOOKING TICKET")
    y -= 28

    c.setFont("Helvetica", 11)
    c.drawString(50, y, f"Booking ID: {record.get('booking_id', '—')}")
    y -= 20
    c.drawString(50, y, f"Ticket No:  {record.get('ticket_number', '—')}")
    y -= 20
    c.drawString(50, y, f"Type:       {str(record.get('type', '—')).upper()}")
    y -= 20
    c.drawString(50, y, f"Name:       {_get_display_name(record)}")
    y -= 20
    c.drawString(50, y, f"Passenger:  {record.get('passenger_name', '—')}")
    y -= 20
    c.drawString(50, y, f"Email:      {record.get('email', '—')}")
    y -= 20
    c.drawString(50, y, f"Date:       {_get_date_display(record)}")
    y -= 20
    c.drawString(50, y, f"Amount:     Rs {record.get('amount', 0):,.2f}")
    y -= 20
    c.drawString(50, y, f"Payment:    {record.get('payment_method', '—')}")
    y -= 20
    c.drawString(50, y, f"Status:     {record.get('status', '—').upper()}")
    y -= 30

    # QR-like booking code (placeholder: bordered box with code)
    code = record.get("ticket_number", "") or record.get("booking_id", "")
    c.rect(50, y - 55, 120, 50)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(55, y - 25, "BOOKING CODE")
    c.setFont("Helvetica", 14)
    c.drawString(55, y - 45, code[:12])
    y -= 70

    c.drawString(50, y, "—" * 40)
    y -= 20
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, y, "Thank you for booking with IntelliTrip. This is a demo ticket.")

    c.save()
    buf.seek(0)
    return buf.getvalue()
