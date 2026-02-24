"""
Bookings: GET /bookings/{booking_id}/pdf — generate ticket PDF.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.services.booking.pdf_service import generate_ticket_pdf
from app.services.booking.booking_service import get_booking_by_id

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("/{booking_id}/pdf")
def booking_pdf(booking_id: str):
    """Generate and return ticket PDF for a confirmed booking."""
    pdf_bytes = generate_ticket_pdf(booking_id)
    if not pdf_bytes:
        booking = get_booking_by_id(booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        raise HTTPException(status_code=503, detail="PDF generation not available")
    return Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="ticket-{booking_id}.pdf"'})
