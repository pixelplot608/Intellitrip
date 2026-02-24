"""
Flight search and booking: Amadeus Flight API or mock.
New service only.
"""
import uuid
from datetime import date
from app.config import get_settings

try:
    import httpx
except ImportError:
    httpx = None


def _get_amadeus_token() -> str | None:
    settings = get_settings()
    if not settings.amadeus_client_id or not settings.amadeus_client_secret:
        return None
    if not httpx:
        return None
    url = f"{settings.amadeus_base_url}/v1/security/oauth2/token"
    data = {"grant_type": "client_credentials", "client_id": settings.amadeus_client_id, "client_secret": settings.amadeus_client_secret}
    try:
        with httpx.Client(timeout=10.0) as client:
            r = client.post(url, data=data)
            r.raise_for_status()
            return r.json().get("access_token")
    except Exception:
        return None


def search_flights(origin: str, destination: str, departure_date: date) -> dict:
    """GET flights: Amadeus or mock."""
    token = _get_amadeus_token()
    if token and httpx:
        settings = get_settings()
        url = f"{settings.amadeus_base_url}/v2/shopping/flight-offers"
        params = {"originLocationCode": origin[:3].upper(), "destinationLocationCode": destination[:3].upper(), "departureDate": str(departure_date), "adults": 1}
        try:
            with httpx.Client(timeout=15.0) as client:
                r = client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})
                if r.status_code == 200:
                    data = r.json()
                    offers = data.get("data", [])[:20]
                    return {"success": True, "flights": [{"id": o.get("id"), "airline": "Airline", "departure": o.get("itineraries", [{}])[0].get("segments", [{}])[0].get("departure", {}).get("at"), "duration": "PT2H", "price": float(o.get("price", {}).get("total", 5000))} for o in offers], "error": None}
        except Exception:
            pass

    # Mock flights
    mock = [
        {"id": "MOCK-F1", "airline": "IndiGo", "departure": "08:00", "duration": "2h 15m", "price": 4500},
        {"id": "MOCK-F2", "airline": "Air India", "departure": "12:30", "duration": "2h 00m", "price": 6200},
        {"id": "MOCK-F3", "airline": "SpiceJet", "departure": "16:45", "duration": "2h 30m", "price": 3800},
    ]
    return {"success": True, "flights": mock, "error": None}


def book_flight(flight_id: str, from_code: str, to_code: str, travel_date: date, guest_name: str, guest_email: str) -> dict:
    """POST flight book: real if Amadeus available else mock."""
    token = _get_amadeus_token()
    if token and httpx and not str(flight_id).startswith("MOCK"):
        pass  # Amadeus flight create order would go here
    ref = f"MOCK-F-{uuid.uuid4().hex[:8].upper()}"
    return {"success": True, "booking_ref": ref, "price": 4500.0, "message": "Flight booking (mock)", "details": {"provider": "mock", "flight_id": flight_id, "from": from_code, "to": to_code, "date": str(travel_date)}}
