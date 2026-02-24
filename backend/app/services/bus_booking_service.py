"""
Bus search and booking: mock. Always 30–50 results. Book returns payment_required.
"""
import random
from datetime import date
from app.services.booking.booking_service import create_temp_booking

MOCK_OPERATORS = [
    "RedBus", "AbhiBus", "SR Travels", "Orange Travels", "VRL Travels",
    "Neeta Travels", "Shrinath Travels", "National Travels", "Royal Travels", "KPN Travels",
]


def search_buses(origin: str, destination: str, travel_date: date, min_count: int = 35) -> dict:
    n = random.randint(min_count, min_count + 15)
    buses = []
    for i in range(n):
        buses.append({
            "id": f"BUS-{origin[:3].upper()}-{destination[:3].upper()}-{i}",
            "operator": random.choice(MOCK_OPERATORS),
            "departure": f"{random.randint(5, 21):02d}:{random.choice([0, 15, 30, 45]):02d}",
            "duration": f"{random.randint(3, 8)}h {random.choice([0, 15, 30])}m",
            "price": random.randint(350, 1200),
        })
    buses.sort(key=lambda x: x["price"])
    return {"success": True, "buses": buses, "error": None}


def book_bus(bus_id: str, from_place: str, to_place: str, travel_date: date, guest_name: str, guest_email: str) -> dict:
    """Legacy: instant mock confirm (for /bus-book). Use book_bus_temp + payment/process for new flow."""
    import uuid
    ref = f"MOCK-B-{uuid.uuid4().hex[:8].upper()}"
    return {"success": True, "booking_ref": ref, "price": 600.0, "message": "Bus booking (mock)", "details": {"provider": "mock", "bus_id": bus_id, "from": from_place, "to": to_place, "date": str(travel_date)}}


def book_bus_temp(
    bus_id: str,
    operator: str,
    from_place: str,
    to_place: str,
    travel_date: str,
    guest_name: str,
    email: str,
    amount: float,
    user_id: str | None = None,
) -> dict:
    """Create temp bus booking. Returns payment_required."""
    temp_id = create_temp_booking(
        booking_type="bus",
        user_id=user_id or email,
        item_id=bus_id,
        details={"operator": operator, "from": from_place, "to": to_place, "date": travel_date},
        passenger_name=guest_name,
        email=email,
        amount=amount,
    )
    return {"status": "payment_required", "booking_temp_id": temp_id, "amount": amount, "message": "Proceed to payment"}
