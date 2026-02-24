# Hotel booking: Amadeus or mock. New service only.
import uuid
from datetime import date
from app.config import get_settings

try:
    import httpx
except ImportError:
    httpx = None


def _get_amadeus_token():
    s = get_settings()
    if not s.amadeus_client_id or not s.amadeus_client_secret:
        return None
    if not httpx:
        return None
    try:
        with httpx.Client(timeout=10.0) as c:
            r = c.post(f"{s.amadeus_base_url}/v1/security/oauth2/token", data={"grant_type": "client_credentials", "client_id": s.amadeus_client_id, "client_secret": s.amadeus_client_secret})
            r.raise_for_status()
            return r.json().get("access_token")
    except Exception:
        return None


def book_hotel(hotel_id, checkin, checkout, guest_name, guest_email, guest_phone=None):
    token = _get_amadeus_token()
    if token and httpx:
        s = get_settings()
        try:
            with httpx.Client(timeout=15.0) as c:
                r = c.post(f"{s.amadeus_base_url}/v1/booking/hotel-bookings", json={"data": {"offerId": hotel_id, "guests": [{"name": {"title": "MR", "givenName": "Guest", "familyName": "User"}, "contact": {"email": guest_email, "phone": guest_phone or "+910000000000"}}], "payments": [{"method": "creditCard", "card": {"vendorCode": "VI", "cardNumber": "4111111111111111", "expiryDate": "2026-12"}}]}}, headers={"Authorization": f"Bearer {token}"})
                if r.status_code == 200:
                    d = r.json()
                    b = d.get("data", {}).get("booking", {})
                    return {"success": True, "booking_ref": b.get("reference", uuid.uuid4().hex[:8].upper()), "price": float(b.get("total", 5000)), "message": "Hotel booked via Amadeus", "details": {"provider": "amadeus"}}
        except Exception:
            pass
    ref = f"MOCK-H-{uuid.uuid4().hex[:8].upper()}"
    return {"success": True, "booking_ref": ref, "price": 4500.0, "message": "Mock hotel booking", "details": {"provider": "mock", "hotel_id": hotel_id, "checkin": str(checkin), "checkout": str(checkout)}}
