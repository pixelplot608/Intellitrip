from pydantic import BaseModel


class CreatePaymentIntentRequest(BaseModel):
    amount: float
    currency: str = "inr"
    booking_ref: str
    provider: str


class CreatePaymentIntentResponse(BaseModel):
    success: bool
    client_secret: str | None = None
    order_id: str | None = None
    key_id: str | None = None
    message: str | None = None


class PaymentProcessRequest(BaseModel):
    """Common payment simulation: UPI | CARD | GPAY."""
    booking_temp_id: str
    payment_method: str  # UPI | CARD | GPAY
    amount: float
