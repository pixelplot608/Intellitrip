"""
Fetch hospitals, clinics, and police stations within 5 km via OpenStreetMap Overpass API.
"""
import httpx
from app.schemas.nearby_services import NearbyPlace, NearbyServicesResponse

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
RADIUS_M = 5000
TIMEOUT = 25.0


def _build_query(lat: float, lng: float) -> str:
    return f"""[out:json][timeout:{int(TIMEOUT)}];
(
  node["amenity"="hospital"](around:{RADIUS_M},{lat},{lng});
  way["amenity"="hospital"](around:{RADIUS_M},{lat},{lng});
  node["amenity"="clinic"](around:{RADIUS_M},{lat},{lng});
  way["amenity"="clinic"](around:{RADIUS_M},{lat},{lng});
  node["amenity"="police"](around:{RADIUS_M},{lat},{lng});
  way["amenity"="police"](around:{RADIUS_M},{lat},{lng});
);
out center body;
"""


def _element_to_place(el: dict, place_type: str) -> NearbyPlace | None:
    tags = el.get("tags") or {}
    name = tags.get("name") or tags.get("brand") or None
    lat, lng = None, None
    if el.get("type") == "node":
        lat, lng = el.get("lat"), el.get("lon")
    else:
        center = el.get("center") or {}
        lat, lng = center.get("lat"), center.get("lon")
    if lat is None or lng is None:
        return None
    address = ", ".join(
        filter(None, [
            tags.get("addr:street"),
            tags.get("addr:city"),
            tags.get("addr:postcode"),
        ])
    ) or None
    opening_hours = tags.get("opening_hours") or "Not available"
    return NearbyPlace(
        name=name,
        lat=float(lat),
        lng=float(lng),
        type=place_type,
        address=address,
        opening_hours=opening_hours,
    )


def fetch_nearby_services(lat: float, lng: float) -> NearbyServicesResponse:
    """Query Overpass for hospitals, clinics, police within 5 km. Synchronous for simplicity."""
    query = _build_query(lat, lng)
    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            resp = client.post(OVERPASS_URL, data={"data": query})
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPError, httpx.TimeoutException, ValueError):
        return NearbyServicesResponse(hospitals=[], clinics=[], police=[])
    elements = data.get("elements") or []
    hospitals: list[NearbyPlace] = []
    clinics: list[NearbyPlace] = []
    police: list[NearbyPlace] = []
    for el in elements:
        tags = el.get("tags") or {}
        amenity = tags.get("amenity")
        if amenity == "hospital":
            p = _element_to_place(el, "hospital")
            if p:
                hospitals.append(p)
        elif amenity == "clinic":
            p = _element_to_place(el, "clinic")
            if p:
                clinics.append(p)
        elif amenity == "police":
            p = _element_to_place(el, "police")
            if p:
                police.append(p)
    return NearbyServicesResponse(hospitals=hospitals, clinics=clinics, police=police)
