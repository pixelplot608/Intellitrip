"""
Public transport recommendations: metro and bus from A to B.
Uses realistic dummy data based on distance when no real API is available.
"""
from __future__ import annotations

import math
from typing import Any

# In-memory cache: (round_lat_from, round_lng_from, round_lat_to, round_lng_to) -> payload
_cache: dict[tuple[float, float, float, float], dict[str, Any]] = {}
_CACHE_PRECISION = 3  # round to 3 decimals for cache key


def _round_coord(c: float) -> float:
    return round(c, _CACHE_PRECISION)


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return R * c


def _station_name(prefix: str, lat: float, lng: float) -> str:
    """Deterministic realistic-looking station/stop name from coords."""
    idx = (int(abs(lat) * 100) + int(abs(lng) * 100)) % 20
    names = ("Calangute", "Baga", "Candolim", "Panjim", "Margao", "Vasco", "Mapusa", "Anjuna", "Vagator", "Colva", "Dona Paula", "Miramar", "Sinquerim", "Arambol", "Morjim", "Agonda", "Palolem", "Cavelossim", "Benaulim", "Betul")
    return f"{names[idx]} {prefix}"


def _dummy_metro(distance_km: float, from_lat: float, from_lng: float, to_lat: float, to_lng: float) -> dict[str, Any]:
    if distance_km < 0.1:
        return {"available": False, "nearest_station": None, "distance_km": 0, "line": None, "from_station": None, "to_station": None, "stops": 0, "time_min": 0}
    stops = max(1, min(15, int(distance_km / 2.5) + 1))
    time_min = max(5, min(45, int(distance_km * 4) + 2))
    dist_to_station = round(min(2.0, distance_km * 0.15), 1)
    return {
        "available": True,
        "nearest_station": _station_name("Metro Station", from_lat, from_lng),
        "distance_km": round(dist_to_station, 1),
        "line": "Blue Line" if (from_lat + from_lng) % 2 < 1 else "Green Line",
        "from_station": _station_name("", from_lat, from_lng),
        "to_station": _station_name("", to_lat, to_lng),
        "stops": stops,
        "time_min": time_min,
    }


def _dummy_bus(distance_km: float, from_lat: float, from_lng: float, to_lat: float, to_lng: float) -> dict[str, Any]:
    if distance_km < 0.1:
        return {"available": False, "bus_no": None, "from_stop": None, "to_stop": None, "stops": 0, "time_min": 0}
    stops = max(1, min(20, int(distance_km / 1.2) + 1))
    time_min = max(8, min(60, int(distance_km * 3) + 5))
    bus_no = str(100 + (int(from_lat * 10) + int(from_lng * 10)) % 90)
    return {
        "available": True,
        "bus_no": bus_no,
        "from_stop": _station_name("Bus Stop", from_lat, from_lng),
        "to_stop": _station_name("Stop", to_lat, to_lng),
        "stops": stops,
        "time_min": time_min,
    }


def get_public_transport(
    from_lat: float,
    from_lng: float,
    to_lat: float,
    to_lng: float,
) -> dict[str, Any]:
    """
    Return metro and bus suggestions from (from_lat, from_lng) to (to_lat, to_lng).
    Uses realistic dummy data based on haversine distance. Cache key by rounded coords.
    """
    key = (_round_coord(from_lat), _round_coord(from_lng), _round_coord(to_lat), _round_coord(to_lng))
    if key in _cache:
        return _cache[key]
    distance_km = _haversine_km(from_lat, from_lng, to_lat, to_lng)
    metro = _dummy_metro(distance_km, from_lat, from_lng, to_lat, to_lng)
    bus = _dummy_bus(distance_km, from_lat, from_lng, to_lat, to_lng)
    payload = {"metro": metro, "bus": bus}
    _cache[key] = payload
    return payload
