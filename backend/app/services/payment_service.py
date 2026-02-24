"""
Payment: Stripe and Razorpay. Create intent/order and verify.
New service only.
"""
import json
from app.config import get_settings

# Stripe: amount in INR — Stripe uses paise for INR (1 INR = 100 paise)
def create_stripe_payment_intent(amount_inr: float, booking_ref: str) -> dict:
    """Return { client_secret } or { error }."""
    settings = get_settings()
    if not settings.stripe_secret_key:
        return {"error": "Stripe not configured"}
    try:
        import stripe
        stripe.api_key = settings.stripe_secret_key
        amount_paise = int(round(amount_inr * 100))
        intent = stripe.PaymentIntent.create(
            amount=amount_paise,
            currency="inr",
            metadata={"booking_ref": booking_ref},
            automatic_payment_methods={"enabled": True},
        )
        return {"client_secret": intent.client_secret, "key_id": settings.stripe_publishable_key}
    except Exception as e:
        return {"error": str(e)}


def create_razorpay_order(amount_inr: float, booking_ref: str) -> dict:
    """Return { order_id, key_id } or { error }."""
    settings = get_settings()
    if not settings.razorpay_key_id or not settings.razorpay_secret:
        return {"error": "Razorpay not configured"}
    try:
        import razorpay
        client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_secret))
        amount_paise = int(round(amount_inr * 100))
        data = {"amount": amount_paise, "currency": "INR", "receipt": booking_ref}
        order = client.order.create(data=data)
        return {"order_id": order["id"], "key_id": settings.razorpay_key_id}
    except Exception as e:
        return {"error": str(e)}


def verify_razorpay_signature(order_id: str, payment_id: str, signature: str) -> bool:
    settings = get_settings()
    if not settings.razorpay_secret:
        return False
    try:
        import razorpay
        client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_secret))
        client.utility.verify_payment_signature({"razorpay_order_id": order_id, "razorpay_payment_id": payment_id, "razorpay_signature": signature})
        return True
    except Exception:
        return False
