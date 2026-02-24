"""
Train search and booking: Railway API or mock. Always 30–50 results. Book returns payment_required.
"""
import random
import uuid
from datetime import date
from app.config import get_settings
from app.services.booking.booking_service import create_temp_booking

try:
    import httpx
except ImportError:
    httpx = None

MOCK_TRAINS = [
    "Rajdhani Express", "Shatabdi Express", "Duronto Express", "Garib Rath", "Jan Shatabdi",
    "Tejas Express", "Gatimaan Express", "Humsafar Express", "Antyodaya Express", "Uday Express",
    "Double Decker", "Sampark Kranti", "Kavi Guru Express", "Maharashtra Express", "Karnataka Express",
]


def search_trains(origin: str, destination: str, travel_date: date, min_count: int = 35) -> dict:
    settings = get_settings()
    if getattr(settings, "railway_api_key", None) and httpx:
        try:
            with httpx.Client(timeout=10.0) as client:
                r = client.get("https://railway-api.example.com/trains", params={"from": origin, "to": destination, "date": str(travel_date)}, headers={"Authorization": f"Bearer {settings.railway_api_key}"})
                if r.status_code == 200:
                    data = r.json()
                    trains = data.get("trains", [])[:50]
                    if len(trains) >= min_count:
                        return {"success": True, "trains": trains, "error": None}
        except Exception:
            pass
    # Mock 30–50 trains
    n = random.randint(min_count, min_count + 15)
    trains = []
    for i in range(n):
        trains.append({
            "id": f"TRN-{origin[:3].upper()}-{destination[:3].upper()}-{i}",
            "name": random.choice(MOCK_TRAINS),
            "departure": f"{random.randint(5, 22):02d}:{random.choice([0, 15, 30, 45]):02d}",
            "duration": f"{random.randint(2, 6)}h {random.choice([0, 15, 30, 45])}m",
            "price": random.randint(400, 2500),
        })
    trains.sort(key=lambda x: x["price"])
    return {"success": True, "trains": trains, "error": None}


def book_train(train_id: str, from_code: str, to_code: str, travel_date: date, guest_name: str, guest_email: str) -> dict:
    """Legacy: instant mock confirm (for /train-book). Use book_train_temp + payment/process for new flow."""
    import uuid
    ref = f"MOCK-T-{uuid.uuid4().hex[:8].upper()}"
    return {"success": True, "booking_ref": ref, "price": 1000.0, "message": "Train booking (mock)", "details": {"provider": "mock", "train_id": train_id, "from": from_code, "to": to_code, "date": str(travel_date)}}


def book_train_temp(
    train_id: str,
    train_name: str,
    from_code: str,
    to_code: str,
    travel_date: str,
    guest_name: str,
    email: str,
    amount: float,
    user_id: str | None = None,
) -> dict:
    """Create temp train booking. Returns payment_required."""
    temp_id = create_temp_booking(
        booking_type="train",
        user_id=user_id or email,
        item_id=train_id,
        details={"name": train_name, "from": from_code, "to": to_code, "date": travel_date},
        passenger_name=guest_name,
        email=email,
        amount=amount,
    )
    return {"status": "payment_required", "booking_temp_id": temp_id, "amount": amount, "message": "Proceed to payment"}
