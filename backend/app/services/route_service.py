"""
Day route generation: sequential routing between itinerary spots (no live GPS).
Uses OSRM public API for drive/walk/cycle. Returns full polyline, total distance, ETA, segments.
"""
from __future__ import annotations
import httpx

OSRM_BASE = "https://router.project-osrm.org/route/v1"
PROFILES = ("driving", "walking", "cycling")


def _point_valid(p: dict) -> bool:
    lat = p.get("lat")
    lng = p.get("lng")
    if lat is None or lng is None:
        return False
    try:
        float(lat)
        float(lng)
        return True
    except (TypeError, ValueError):
        return False


def _coords_to_osrm(activities: list[dict]) -> list[tuple[float, float]]:
    out = []
    for a in activities:
        if not _point_valid(a):
            continue
        try:
            lat, lng = float(a["lat"]), float(a["lng"])
        except (TypeError, ValueError):
            continue
        out.append((lat, lng))
    return out


def _geojson_to_latlngs(geom: dict) -> list[list[float]]:
    """OSRM returns geometry.coordinates as [lng, lat]. Return list of [lat, lng] for Leaflet."""
    coords = geom.get("coordinates") or []
    return [[c[1], c[0]] for c in coords]


def generate_day_route(
    itinerary_day_activities: list[dict],
    profile: str = "driving",
) -> dict:
    """
    Generate sequential route for a day's activities (spot 1 → 2 → 3 → ...).
    No user location; route is only between itinerary points in order.

    itinerary_day_activities: list of { lat, lng, title? } in correct order.
    profile: "driving" | "walking" | "cycling".

    Returns:
    {
      "full_polyline": [[lat, lng], ...],
      "total_distance_km": float,
      "total_duration_min": int,
      "segments": [{"from_index": 0, "to_index": 1, "distance_km": float, "duration_min": int}, ...]
    }
    """
    points = _coords_to_osrm(itinerary_day_activities)
    if len(points) < 2:
        return {
            "full_polyline": [[p[0], p[1]] for p in points],
            "total_distance_km": 0.0,
            "total_duration_min": 0,
            "segments": [],
        }

    profile = profile if profile in PROFILES else "driving"
    # OSRM waypoints: lng,lat;lng,lat;...
    waypoints = ";".join(f"{lng},{lat}" for lat, lng in points)
    url = f"{OSRM_BASE}/{profile}/{waypoints}"
    params = {"overview": "full", "geometries": "geojson"}

    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPError, Exception):
        return {
            "full_polyline": [[p[0], p[1]] for p in points],
            "total_distance_km": 0.0,
            "total_duration_min": 0,
            "segments": [],
        }

    routes = data.get("routes") or []
    if not routes:
        return {
            "full_polyline": [[p[0], p[1]] for p in points],
            "total_distance_km": 0.0,
            "total_duration_min": 0,
            "segments": [],
        }

    route = routes[0]
    geometry = route.get("geometry") or {}
    full_polyline = _geojson_to_latlngs(geometry)
    total_distance_m = route.get("distance") or 0
    total_duration_s = route.get("duration") or 0
    legs = route.get("legs") or []

    segments = []
    for i, leg in enumerate(legs):
        if i >= len(points) - 1:
            break
        segments.append({
            "from_index": i,
            "to_index": i + 1,
            "distance_km": round((leg.get("distance") or 0) / 1000.0, 2),
            "duration_min": round((leg.get("duration") or 0) / 60.0),
        })

    return {
        "full_polyline": full_polyline,
        "total_distance_km": round(total_distance_m / 1000.0, 2),
        "total_duration_min": round(total_duration_s / 60.0),
        "segments": segments,
    }
