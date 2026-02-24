"""
Dynamic flight simulation. No external APIs.
Price = distance_km * 3.5 + random(500, 1200). Slight variation per search. Sorted by price.
"""
import random
from datetime import date, time, timedelta
from app.services.travel_simulation.availability import ensure_availability, get_availability

AIRLINES = [
    ("IndiGo", "6E"),
    ("Air India", "AI"),
    ("Vistara", "UK"),
    ("SpiceJet", "SG"),
]

# Approximate distance (km) between common city pairs. Key: (from_upper, to_upper)
DISTANCES_KM: dict[tuple[str, str], int] = {
    ("DEL", "BOM"): 1150,
    ("BOM", "DEL"): 1150,
    ("DEL", "BLR"): 1750,
    ("BLR", "DEL"): 1750,
    ("BOM", "BLR"): 845,
    ("BLR", "BOM"): 845,
    ("DEL", "MAA"): 2180,
    ("MAA", "DEL"): 2180,
    ("DEL", "HYD"): 1260,
    ("HYD", "DEL"): 1260,
    ("BOM", "MAA"): 1040,
    ("MAA", "BOM"): 1040,
    ("BLR", "MAA"): 290,
    ("MAA", "BLR"): 290,
    ("BLR", "HYD"): 575,
    ("HYD", "BLR"): 575,
    ("CCU", "DEL"): 1300,
    ("DEL", "CCU"): 1300,
    ("GOI", "BOM"): 440,
    ("BOM", "GOI"): 440,
}
DEFAULT_KM = 800


def _distance_km(from_code: str, to_code: str) -> int:
    f, t = (from_code or "").strip().upper()[:3], (to_code or "").strip().upper()[:3]
    return DISTANCES_KM.get((f, t), DEFAULT_KM)


def _random_time_morning_until_evening() -> time:
    h = random.randint(5, 20)
    m = random.choice([0, 15, 30, 45])
    return time(hour=h, minute=m)


def search_flights_sim(origin: str, destination: str, departure_date: date) -> list[dict]:
    """Generate 8–15 flights, sorted by price. Seats from availability store (stable IDs per route)."""
    from_code = (origin or "").strip().upper()[:3]
    to_code = (destination or "").strip().upper()[:3]
    date_str = departure_date.isoformat()
    dist = _distance_km(from_code, to_code)
    base_price = dist * 3.5
    seed = hash((from_code, to_code, date_str)) % (2**32)
    random.seed(seed)

    flights = []
    n = random.randint(8, 15)
    for i in range(n):
        airline_name, code = random.choice(AIRLINES)
        flight_num = f"{code}-{random.randint(100, 999)}"
        dep_time = _random_time_morning_until_evening()
        duration_mins = max(60, min(180, 45 + dist // 12 + random.randint(-15, 15)))
        arr_delta = timedelta(minutes=duration_mins)
        dep_dt = __import__("datetime").datetime.combine(departure_date, dep_time)
        arr_dt = dep_dt + arr_delta
        arr_time = arr_dt.time()
        price_var = random.uniform(500, 1200)
        peak = random.random() < 0.25
        price = round(base_price + price_var + (300 if peak else 0) + random.uniform(-80, 80), 0)
        price = max(1500, price)
        flight_id = f"FL-{from_code}-{to_code}-{i}"
        seats_initial = random.randint(10, 120)
        seats_left = ensure_availability("flight", flight_id, date_str, seats_initial)

        flights.append({
            "id": flight_id,
            "airline": airline_name,
            "flight_number": flight_num,
            "departure_time": dep_time.strftime("%H:%M"),
            "arrival_time": arr_time.strftime("%H:%M"),
            "duration": f"{duration_mins // 60}h {duration_mins % 60}m",
            "price": int(price),
            "seats_left": seats_left,
            "from_code": from_code,
            "to_code": to_code,
            "date": date_str,
        })
    flights.sort(key=lambda x: x["price"])
    return flights
