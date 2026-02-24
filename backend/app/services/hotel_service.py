"""
Hotel search via Amadeus API. Always return 30–50 results (pad with mock if needed).
"""
import random
import httpx
from app.config import get_settings
from app.services.booking.booking_service import create_temp_booking

# Optional: map common city names to IATA city codes for Amadeus
CITY_TO_IATA = {
    "delhi": "DEL",
    "mumbai": "BOM",
    "bangalore": "BLR",
    "chennai": "MAA",
    "hyderabad": "HYD",
    "goa": "GOI",
    "kolkata": "CCU",
    "kochi": "COK",
    "paris": "PAR",
    "london": "LON",
    "dubai": "DXB",
}

MOCK_HOTEL_NAMES = [
    "Grand Plaza", "Sunrise Inn", "City Central", "Royal Heritage", "Lakeside Resort",
    "Metro Suites", "Green Valley", "Ocean View", "Mountain Lodge", "Star Hotel",
    "Comfort Stay", "Elite Towers", "Pine Resort", "Riverside Hotel", "Palace Inn",
    "Garden Hotel", "Skyline Suites", "Harbor View", "Saffron Stay", "Maple Lodge",
]

# Realistic addresses for mock hotels (demo/jury). Chennai-focused; reused for other cities for consistent demo.
REALISTIC_ADDRESSES = [
    "Mount Road, Anna Salai, Chennai, Tamil Nadu, India",
    "Cathedral Road, Gopalapuram, Chennai, Tamil Nadu, India",
    "OMR Road, Perungudi, Chennai, Tamil Nadu, India",
    "ECR Road, Injambakkam, Chennai, Tamil Nadu, India",
    "T Nagar Main Road, T Nagar, Chennai, Tamil Nadu, India",
    "Nungambakkam High Road, Nungambakkam, Chennai, Tamil Nadu, India",
    "Velachery Main Road, Velachery, Chennai, Tamil Nadu, India",
    "Poonamallee High Road, Kilpauk, Chennai, Tamil Nadu, India",
]


def _get_token() -> str | None:
    """Get Amadeus OAuth2 access token. Returns None on failure or missing config."""
    settings = get_settings()
    if not settings.amadeus_client_id or not settings.amadeus_client_secret:
        return None
    url = f"{settings.amadeus_base_url}/v1/security/oauth2/token"
    data = {
        "grant_type": "client_credentials",
        "client_id": settings.amadeus_client_id,
        "client_secret": settings.amadeus_client_secret,
    }
    try:
        with httpx.Client(timeout=10.0) as client:
            r = client.post(url, data=data)
            r.raise_for_status()
            return r.json().get("access_token")
    except Exception:
        return None


def get_hotels_by_city(city_code: str, limit: int = 50, min_count: int = 35) -> dict:
    """
    Fetch hotel list. Always return at least min_count (30–50). Pad with mock if needed.
    Returns { "success": bool, "hotels": [...], "error": str? }.
    """
    settings = get_settings()
    city_code = (city_code or "").strip().upper()
    if not city_code:
        return {"success": False, "hotels": [], "error": "city_code or city name required"}

    if len(city_code) > 3:
        city_code = CITY_TO_IATA.get(city_code.lower(), city_code[:3].upper() if len(city_code) >= 3 else city_code)

    hotels: list = []
    token = _get_token()
    if token:
        url = f"{settings.amadeus_base_url}/v1/reference-data/locations/hotels/by-city"
        params = {"cityCode": city_code}
        headers = {"Authorization": f"Bearer {token}"}
        try:
            with httpx.Client(timeout=15.0) as client:
                r = client.get(url, params=params, headers=headers)
                if r.status_code == 200:
                    data = r.json()
                    raw = data.get("data") or []
                    for i, h in enumerate(raw[:limit]):
                        addr = (h.get("address") or {})
                        geo = (h.get("geoCode") or {})
                        hotels.append({
                            "id": h.get("hotelId") or h.get("id") or str(i),
                            "name": (h.get("name") or "").strip() or "Unnamed",
                            "address": addr.get("lines", [""])[0] if isinstance(addr.get("lines"), list) else str(addr),
                            "latitude": geo.get("latitude"),
                            "longitude": geo.get("longitude"),
                            "city_code": city_code,
                            "price": random.randint(2500, 12000),
                        })
        except Exception:
            pass

    while len(hotels) < min_count:
        i = len(hotels)
        name = random.choice(MOCK_HOTEL_NAMES) + f" {city_code}"
        hotels.append({
            "id": f"HOTEL-{city_code}-{i}",
            "name": name,
            "address": random.choice(REALISTIC_ADDRESSES),
            "latitude": None,
            "longitude": None,
            "city_code": city_code,
            "price": random.randint(2500, 12000),
        })
    return {"success": True, "hotels": hotels, "error": None}


def book_hotel_temp(
    hotel_id: str,
    hotel_name: str,
    city_code: str,
    checkin: str,
    checkout: str,
    guest_name: str,
    email: str,
    amount: float,
    user_id: str | None = None,
) -> dict:
    """Create temp hotel booking. Returns { status: payment_required, booking_temp_id }."""
    temp_id = create_temp_booking(
        booking_type="hotel",
        user_id=user_id or email,
        item_id=hotel_id,
        details={"name": hotel_name, "city_code": city_code, "checkin": checkin, "checkout": checkout},
        passenger_name=guest_name,
        email=email,
        amount=amount,
    )
    return {"status": "payment_required", "booking_temp_id": temp_id, "amount": amount, "message": "Proceed to payment"}
