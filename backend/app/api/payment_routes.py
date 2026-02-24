"""
Payment endpoints: create-payment-intent, confirm-booking, process (common simulation).
"""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.booking import Booking
from app.schemas.payment import CreatePaymentIntentRequest, CreatePaymentIntentResponse, PaymentProcessRequest
from app.schemas.booking import ConfirmBookingRequest
from app.services.payment_service import create_stripe_payment_intent, create_razorpay_order, verify_razorpay_signature
from app.services.booking.payment_service import process_payment as process_booking_payment

router = APIRouter(tags=["payment"])


@router.post("/payment/process")
def payment_process(body: PaymentProcessRequest):
    """
    Common payment simulation for any booking type (flight/hotel/train/bus).
    Body: booking_temp_id, payment_method (UPI|CARD|GPAY), amount.
    Simulates 2s delay, ~93% success. Returns confirmed booking or 400.
    """
    resp = process_booking_payment(
        booking_temp_id=body.booking_temp_id,
        payment_method=body.payment_method,
        amount=body.amount,
    )
    if resp.get("status") == "failed":
        raise HTTPException(status_code=400, detail=resp.get("message", "Payment failed"))
    return resp


@router.post("/create-payment-intent", response_model=CreatePaymentIntentResponse)
def create_payment_intent(body: CreatePaymentIntentRequest):
    if body.provider == "stripe":
        out = create_stripe_payment_intent(body.amount, body.booking_ref)
        if "error" in out:
            raise HTTPException(status_code=400, detail=out["error"])
        return CreatePaymentIntentResponse(success=True, client_secret=out.get("client_secret"), key_id=out.get("key_id"))
    if body.provider == "razorpay":
        out = create_razorpay_order(body.amount, body.booking_ref)
        if "error" in out:
            raise HTTPException(status_code=400, detail=out["error"])
        return CreatePaymentIntentResponse(success=True, order_id=out.get("order_id"), key_id=out.get("key_id"))
    raise HTTPException(status_code=400, detail="provider must be stripe or razorpay")


@router.post("/confirm-booking")
def confirm_booking(body: ConfirmBookingRequest, db: Session = Depends(get_db)):
    # Optionally verify Razorpay signature if frontend sends it
    booking = db.query(Booking).filter(Booking.booking_ref == body.booking_ref).first()
    if booking:
        booking.payment_id = body.payment_id
        booking.status = "confirmed"
        db.commit()
        return {"success": True, "booking_ref": body.booking_ref, "message": "Booking confirmed"}
    # If no row yet, create one (guest checkout)
    b = Booking(type="hotel", provider="mock", booking_ref=body.booking_ref, payment_id=body.payment_id, details_json=json.dumps({"payment_provider": body.payment_provider}), price=0.0, status="confirmed")
    db.add(b)
    db.commit()
    return {"success": True, "booking_ref": body.booking_ref, "message": "Booking confirmed"}
