"""
Flight service: real Amadeus search (when API key set) + fallback mock.
Safe demo: book returns payment_required; confirm via process_payment.
"""
import random
import logging
from datetime import date, datetime
from typing import Any

try:
    import httpx
except ImportError:
    httpx = None

from app.config import get_settings
from app.services.booking.booking_service import create_temp_booking

logger = logging.getLogger(__name__)

# In-memory list for demo: all confirmed bookings (for profile / my-bookings)
BOOKINGS_DB: list[dict[str, Any]] = []
_bookings_by_id: dict[str, dict[str, Any]] = {}
# Temp bookings: now in app.services.booking.booking_service (unified)
# _temp_bookings no longer used; book_flight uses create_temp_booking

AIRLINES = [
    ("IndiGo", "6E"),
    ("Air India", "AI"),
    ("Vistara", "UK"),
    ("SpiceJet", "SG"),
    ("Akasa Air", "QP"),
]


def _get_amadeus_credentials() -> tuple[str | None, str | None]:
    """Return (client_id, client_secret) from .env. Prefer AMADEUS_API_KEY/SECRET or AMADEUS_CLIENT_ID/SECRET."""
    settings = get_settings()
    cid = getattr(settings, "amadeus_client_id", None) or getattr(settings, "amadeus_api_key", None)
    secret = getattr(settings, "amadeus_client_secret", None) or getattr(settings, "amadeus_api_secret", None)
    if cid and secret:
        return (cid, secret)
    return (None, None)


def _get_amadeus_token() -> str | None:
    cid, secret = _get_amadeus_credentials()
    if not cid or not secret or not httpx:
        return None
    settings = get_settings()
    url = f"{getattr(settings, 'amadeus_base_url', 'https://test.api.amadeus.com')}/v1/security/oauth2/token"
    data = {"grant_type": "client_credentials", "client_id": cid, "client_secret": secret}
    try:
        with httpx.Client(timeout=10.0) as client:
            r = client.post(url, data=data)
            r.raise_for_status()
            return r.json().get("access_token")
    except Exception as e:
        logger.debug("Amadeus token failed: %s", e)
        return None


def _parse_iso_duration(iso: str) -> str:
    """Convert PT2H30M to 2h 30m."""
    if not iso or not iso.startswith("PT"):
        return "2h 0m"
    h, m = 0, 0
    s = iso[2:]
    if "H" in s:
        part, s = s.split("H", 1)
        h = int(part or 0)
    if "M" in s:
        part, s = s.split("M", 1)
        m = int(part or 0)
    return f"{h}h {m}m"


def _normalize_amadeus_offer(offer: dict, from_code: str, to_code: str, travel_date: str) -> dict[str, Any]:
    """Normalize one Amadeus offer: id, airline, flight_number, times, duration, price, available_seats, baggage, refundable, meal."""
    itineraries = offer.get("itineraries") or [{}]
    segments = (itineraries[0].get("segments") or [{}])[0]
    departure = segments.get("departure") or {}
    arrival = segments.get("arrival") or {}
    dep_at = departure.get("at", "")
    arr_at = arrival.get("at", "")
    dep_time = dep_at[11:16] if len(dep_at) >= 16 else "08:00"
    arr_time = arr_at[11:16] if len(arr_at) >= 16 else "10:00"
    duration_iso = segments.get("duration") or "PT2H"
    duration = _parse_iso_duration(duration_iso)
    price_data = offer.get("price") or {}
    total = float(price_data.get("total", 5000))
    traveler_pricing = (offer.get("travelerPricings") or [{}])[0]
    fare_details = (traveler_pricing.get("fareDetailsBySegment") or [{}])[0]
    cabin = (fare_details.get("cabin") or "ECONOMY").upper()
    bag_allowance = fare_details.get("amenities") or []
    baggage = "15kg"
    for a in bag_allowance:
        if isinstance(a, dict) and (a.get("amenityType") or a.get("description")) == "BAGGAGE":
            baggage = a.get("amount") or "15kg"
            if isinstance(baggage, dict):
                baggage = str(baggage.get("quantity", 1)) + " piece(s)"
            break
    refundable = (offer.get("refundable") or fare_details.get("refundable") or False) if isinstance(offer.get("refundable"), bool) else False
    meal = "Meal included" if cabin != "ECONOMY" else "Snack"
    carrier = segments.get("carrierCode") or "XX"
    number = segments.get("number") or "100"
    flight_number = f"{carrier}-{number}"
    validating = offer.get("validatingAirlineCodes") or [carrier]
    carrier_code = validating[0] if validating else carrier
    airline_names = {"AI": "Air India", "6E": "IndiGo", "UK": "Vistara", "SG": "SpiceJet"}
    airline = airline_names.get(carrier_code, carrier_code if len(str(carrier_code)) > 2 else "Airline")
    return {
        "id": str(offer.get("id", "")),
        "airline": airline,
        "flight_number": flight_number,
        "departure_time": dep_time,
        "arrival_time": arr_time,
        "duration": duration,
        "price": round(total, 0),
        "available_seats": random.randint(5, 80),
        "baggage": baggage,
        "refundable": refundable,
        "meal": meal,
    }


def _generate_mock_flights(from_city: str, to_city: str, travel_date: date, passengers: int, min_count: int = 35) -> list[dict[str, Any]]:
    """Generate at least min_count realistic mock flights. Price ₹3500–₹9000, random times, seats 5–120."""
    from_code = (from_city or "DEL").strip().upper()[:3]
    to_code = (to_city or "BOM").strip().upper()[:3]
    date_str = travel_date.isoformat()
    seed = hash((from_code, to_code, date_str)) % (2**32)
    flights = []
    n = max(min_count, random.randint(min_count, min_count + 15))
    for i in range(n):
        random.seed(seed + i * 7)
        airline_name, code = random.choice(AIRLINES)
        flight_num = f"{code}-{random.randint(100, 999)}"
        dep_h, dep_m = random.randint(5, 21), random.choice([0, 15, 30, 45])
        dur_mins = random.randint(55, 185)
        dep_time = f"{dep_h:02d}:{dep_m:02d}"
        arr_h = dep_h + (dur_mins // 60)
        arr_m = dep_m + (dur_mins % 60)
        if arr_m >= 60:
            arr_h += 1
            arr_m -= 60
        arr_time = f"{arr_h:02d}:{arr_m:02d}"
        duration = f"{dur_mins // 60}h {dur_mins % 60}m"
        price = random.randint(3500, 9000)
        refundable = random.random() < 0.4
        flights.append({
            "id": f"FL-{from_code}-{to_code}-{i}",
            "airline": airline_name,
            "flight_number": flight_num,
            "departure_time": dep_time,
            "arrival_time": arr_time,
            "duration": duration,
            "price": float(price),
            "available_seats": random.randint(5, 120),
            "baggage": "15kg",
            "refundable": refundable,
            "meal": "Snack" if random.random() < 0.7 else "Meal included",
        })
    flights.sort(key=lambda x: x["price"])
    return flights


def search_flights(from_city: str, to_city: str, travel_date: date, passengers: int = 1) -> dict[str, Any]:
    """
    1. If Amadeus works → return real flights.
    2. If fails → generate mock. Always return at least 35 flights.
    """
    from_code = (from_city or "").strip().upper()[:3] or "DEL"
    to_code = (to_city or "").strip().upper()[:3] or "BOM"
    date_str = travel_date.isoformat()
    if not from_code or not to_code:
        return {"success": False, "flights": [], "error": "from_city and to_city required"}

    MIN_FLIGHTS = 35
    results: list[dict[str, Any]] = []

    token = _get_amadeus_token()
    if token and httpx:
        settings = get_settings()
        url = f"{getattr(settings, 'amadeus_base_url', 'https://test.api.amadeus.com')}/v2/shopping/flight-offers"
        params = {
            "originLocationCode": from_code,
            "destinationLocationCode": to_code,
            "departureDate": date_str,
            "adults": min(max(1, passengers), 9),
        }
        try:
            logger.info("Using Amadeus API")
            with httpx.Client(timeout=12.0) as client:
                r = client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})
                if r.status_code == 200:
                    data = r.json()
                    offers = data.get("data") or []
                    results = [_normalize_amadeus_offer(o, from_code, to_code, date_str) for o in offers[:50]]
        except Exception as e:
            logger.debug("Amadeus search failed: %s", e)

    if len(results) < MIN_FLIGHTS:
        logger.info("Fallback flights generated (min %d)", MIN_FLIGHTS)
        extra = _generate_mock_flights(from_city, to_city, travel_date, passengers, min_count=MIN_FLIGHTS - len(results))
        seen_ids = {f["id"] for f in results}
        for f in extra:
            if f["id"] not in seen_ids:
                seen_ids.add(f["id"])
                results.append(f)
        results.sort(key=lambda x: x["price"])

    if not results:
        results = _generate_mock_flights(from_city, to_city, travel_date, passengers, min_count=MIN_FLIGHTS)
    return {"success": True, "flights": results, "error": None}


def book_flight(
    flight_id: str,
    passenger_name: str,
    email: str,
    from_city: str = "",
    to_city: str = "",
    travel_date: str = "",
    flight_details: dict | None = None,
    user_id: str | None = None,
) -> dict[str, Any]:
    """
    Do NOT confirm instantly. Create temp booking in unified store; return payment_required and booking_temp_id.
    Confirm via POST /api/payment/process.
    """
    from_code = (from_city or "").strip().upper()[:3] or "DEL"
    to_code = (to_city or "").strip().upper()[:3] or "BOM"
    date_str = travel_date or ""
    details = flight_details or {}
    amount = float(details.get("price", 0))
    details_for_store = {
        "airline": details.get("airline", "Airline"),
        "flight_number": details.get("flight_number", "FL-XXX"),
        "departure_time": details.get("departure_time", "08:00"),
        "arrival_time": details.get("arrival_time", "10:00"),
        "duration": details.get("duration", "2h 0m"),
        "from_city": from_code,
        "to_city": to_code,
        "date": date_str,
        "route": f"{from_code} → {to_code}",
        "baggage": details.get("baggage", "15kg"),
        "refundable": details.get("refundable", False),
    }
    temp_id = create_temp_booking(
        booking_type="flight",
        user_id=user_id or email,
        item_id=flight_id,
        details=details_for_store,
        passenger_name=passenger_name,
        email=email,
        amount=amount,
    )
    return {
        "status": "payment_required",
        "booking_temp_id": temp_id,
        "amount": amount,
        "message": "Proceed to payment",
    }


def process_payment(booking_temp_id: str, payment_method: str, amount: float) -> dict[str, Any]:
    """
    Delegated to app.services.booking.payment_service. Kept for backward compat; prefer POST /api/payment/process.
    """
    from app.services.booking.payment_service import process_payment as common_process
    return common_process(booking_temp_id, payment_method, amount)


def get_booking(booking_id: str) -> dict[str, Any] | None:
    from app.services.booking.booking_service import get_booking_by_id
    b = get_booking_by_id(booking_id)
    if b:
        return _booking_to_legacy_shape(b)
    return _bookings_by_id.get(booking_id)


def _booking_to_legacy_shape(b: dict[str, Any]) -> dict[str, Any]:
    """Map unified booking to legacy flight shape for GET /flights/booking/{id}."""
    d = b.get("details") or {}
    return {
        "booking_id": b.get("booking_id"),
        "ticket_number": b.get("ticket_number"),
        "status": b.get("status"),
        "payment_status": "paid",
        "payment_method": b.get("payment_method"),
        "flight_id": b.get("item_id"),
        "passenger_name": b.get("passenger_name"),
        "email": b.get("email"),
        "from_city": d.get("from_city"),
        "to_city": d.get("to_city"),
        "date": d.get("date"),
        "route": d.get("route"),
        "airline": d.get("airline"),
        "flight_number": d.get("flight_number"),
        "departure_time": d.get("departure_time"),
        "arrival_time": d.get("arrival_time"),
        "duration": d.get("duration"),
        "price": b.get("amount"),
        "flight_details": {
            "id": b.get("item_id"),
            "airline": d.get("airline"),
            "flight_number": d.get("flight_number"),
            "departure_time": d.get("departure_time"),
            "arrival_time": d.get("arrival_time"),
            "duration": d.get("duration"),
            "price": b.get("amount"),
            "from_city": d.get("from_city"),
            "to_city": d.get("to_city"),
            "date": d.get("date"),
        },
    }


def get_my_bookings(email: str) -> list[dict[str, Any]]:
    """Return all flight bookings for the given email (from unified store)."""
    from app.services.booking.booking_service import get_all_bookings_by_user
    all_b = get_all_bookings_by_user(email)
    out = []
    for b in all_b:
        if b.get("type") != "flight":
            continue
        out.append(_booking_to_legacy_shape(b))
    return out
