"""
Hotel scoring: price, distance to first attraction, rating. Best value + explanation + confidence.
New module only. Does not modify booking system.
"""
from __future__ import annotations
import math

def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Approximate km between two points."""
    if None in (lat1, lon1, lat2, lon2):
        return 10.0
    R = 6371
    a = math.radians(lat2 - lat1)
    b = math.radians(lon2 - lon1)
    x = math.sin(a/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(b/2)**2
    return 2 * R * math.asin(math.sqrt(x))


def score_hotel(
    hotel: dict,
    attraction_lat: float,
    attraction_lon: float,
    max_price: float = 15000.0,
) -> float:
    """
    Score 0-1. Lower price better, lower distance better, higher rating better.
    hotel: { latitude, longitude, price?, rating? }
    """
    price = float((hotel.get("price") or 5000))
    if price <= 0:
        price = 5000
    rating = float((hotel.get("rating") or 4.0))
    rating = max(0.1, min(5.0, rating))
    dist_km = _haversine_km(
        hotel.get("latitude"), hotel.get("longitude"),
        attraction_lat, attraction_lon,
    )
    price_norm = 1.0 - min(1.0, price / max_price)
    dist_norm = 1.0 - min(1.0, dist_km / 15.0)
    rating_norm = rating / 5.0
    return 0.35 * price_norm + 0.35 * dist_norm + 0.30 * rating_norm


def get_best_hotel(
    hotels: list[dict],
    attraction_lat: float,
    attraction_lon: float,
    max_price: float = 15000.0,
) -> dict:
    """
    Return best-value hotel with explanation and confidence.
    hotels: list of { id, name, address?, latitude?, longitude?, price?, rating? }
    """
    if not hotels:
        return {
            "best_hotel": None,
            "explanation": "No hotels to score.",
            "confidence": 0.0,
        }
    scored = [(score_hotel(h, attraction_lat, attraction_lon, max_price), h) for h in hotels]
    scored.sort(key=lambda x: -x[0])
    best_score, best = scored[0]
    dist_km = _haversine_km(
        best.get("latitude"), best.get("longitude"),
        attraction_lat, attraction_lon,
    )
    explanation = (
        f"{best.get('name', 'Hotel')} recommended: best value by price, distance to first attraction ({dist_km:.1f} km), and rating."
    )
    confidence = min(0.92, 0.70 + best_score * 0.22)
    return {
        "best_hotel": {**best, "score": round(best_score, 4)},
        "explanation": explanation,
        "confidence": round(confidence, 2),
    }
