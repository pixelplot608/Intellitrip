"""
Smart mock public transport: realistic metro/bus guidance by distance and place name.
No real API; used when lat/lng are missing or for consistent demo data.
"""
from __future__ import annotations

import random
from typing import Any


def _seed_from_place(place_name: str) -> None:
    """Deterministic seed from place name so same place gets same mock result."""
    h = sum(ord(c) for c in (place_name or "place"))
    random.seed(h)


def _pick_bus_no(place_name: str) -> str:
    _seed_from_place(place_name)
    options = ["5A", "13B", "21A", "47C", "101", "202", "33A", "18B", "9C", "55"]
    return random.choice(options)


def _pick_metro_line(place_name: str) -> str:
    _seed_from_place(place_name)
    return random.choice(["Red Line", "Blue Line", "Green Line"])


def _pick_feeder_bus(place_name: str) -> str:
    _seed_from_place(place_name)
    return random.choice(["21A", "12B", "8C", "15A"])


def get_mock_transport(distance_km: float, place_name: str) -> dict[str, Any]:
    """
    Return realistic structured metro/bus guidance by distance.
    - distance < 2 km: walk + local bus, 8–12 min
    - 2–8 km: direct bus (realistic bus no, stops 3–7, time from distance)
    - > 8 km: metro (line, 2–5 stops) + feeder bus
    """
    place = (place_name or "Destination").strip()
    if not place:
        place = "Destination"
    _seed_from_place(place)

    if distance_km < 2:
        time_min = random.randint(8, 12)
        bus_no = "5A"
        return {
            "metro": {"available": False, "line": None, "from_station": None, "to_station": None, "stops": 0, "time_min": 0},
            "bus": {
                "available": True,
                "bus_no": bus_no,
                "from_stop": "Nearby stop",
                "to_stop": f"{place} Stop",
                "stops": 2,
                "time_min": time_min,
            },
            "short_trip": {
                "mode": "walk + local bus",
                "bus": f"Take Bus {bus_no} from nearby stop",
                "time_min": time_min,
            },
        }

    if distance_km <= 8:
        bus_no = _pick_bus_no(place)
        stops = random.randint(3, 7)
        time_min = int(distance_km * 2) + random.randint(2, 5)
        time_min = max(10, min(45, time_min))
        return {
            "metro": {"available": False, "line": None, "from_station": None, "to_station": None, "stops": 0, "time_min": 0},
            "bus": {
                "available": True,
                "bus_no": bus_no,
                "from_stop": "Nearest Bus Stop",
                "to_stop": f"{place} Stop",
                "stops": stops,
                "time_min": time_min,
            },
        }

    metro_line = _pick_metro_line(place)
    metro_stops = random.randint(2, 5)
    metro_time = max(8, min(35, int(distance_km * 1.5)))
    feeder = _pick_feeder_bus(place)
    return {
        "metro": {
            "available": True,
            "nearest_station": "Nearest Metro Station",
            "distance_km": 0.5,
            "line": metro_line,
            "from_station": "Nearest Metro",
            "to_station": f"{place} Metro",
            "stops": metro_stops,
            "time_min": metro_time,
        },
        "bus": {
            "available": True,
            "bus_no": feeder,
            "from_stop": "Metro feeder stop",
            "to_stop": f"{place} Stop",
            "stops": 1,
            "time_min": 5,
        },
    }
