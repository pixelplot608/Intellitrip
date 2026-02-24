"""
Google Places API integration for real places, ratings, addresses, and photos.
Uses legacy Places API. Fails gracefully when GOOGLE_PLACES_API_KEY is missing.
"""
from __future__ import annotations

import os
import time
from typing import Any

import httpx

# In-memory cache: key -> (payload, expiry_ts)
_cache: dict[str, tuple[Any, float]] = {}
_CACHE_TTL_SEC = 3600  # 1 hour

BASE_URL = "https://maps.googleapis.com/maps/api/place"


def _get_api_key() -> str | None:
    key = os.environ.get("GOOGLE_PLACES_API_KEY") or os.environ.get("GOOGLE_MAPS_API_KEY")
    return key if key and key.strip() else None


def _cache_get(key: str) -> Any | None:
    if key not in _cache:
        return None
    payload, expiry = _cache[key]
    if time.time() > expiry:
        del _cache[key]
        return None
    return payload


def _cache_set(key: str, value: Any, ttl_sec: float = _CACHE_TTL_SEC) -> None:
    _cache[key] = (value, time.time() + ttl_sec)


def get_photo_url(photo_reference: str) -> str | None:
    """Build Google Place photo URL. Caller must use backend proxy so key is not exposed."""
    key = _get_api_key()
    if not key or not photo_reference:
        return None
    return f"{BASE_URL}/photo?maxwidth=800&photo_reference={photo_reference}&key={key}"


def search_places(query: str, location: tuple[float, float] | None = None) -> list[dict[str, Any]]:
    """
    Call Google Places Text Search (legacy). Returns top results with name, rating,
    user_ratings_total, formatted_address, lat/lng, place_id, and up to 3 photo references.
    """
    api_key = _get_api_key()
    if not api_key:
        return []

    cache_key = f"search:{query}:{location}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    params: dict[str, str | int] = {"query": query, "key": api_key}
    if location:
        params["location"] = f"{location[0]},{location[1]}"
        params["radius"] = 50000

    try:
        with httpx.Client(timeout=15.0) as client:
            r = client.get(f"{BASE_URL}/textsearch/json", params=params)
            r.raise_for_status()
            data = r.json()
    except Exception:
        return []

    if data.get("status") != "OK" and data.get("status") != "ZERO_RESULTS":
        return []

    results = data.get("results") or []
    out: list[dict[str, Any]] = []
    for p in results[:15]:
        geo = (p.get("geometry") or {}).get("location") or {}
        photos = (p.get("photos") or [])[:3]
        photo_refs = [x.get("photo_reference") for x in photos if x.get("photo_reference")]
        out.append({
            "name": p.get("name") or "",
            "rating": p.get("rating"),
            "user_ratings_total": p.get("user_ratings_total"),
            "formatted_address": p.get("formatted_address") or "",
            "lat": geo.get("lat"),
            "lng": geo.get("lng"),
            "place_id": p.get("place_id") or "",
            "photo_references": photo_refs,
        })
    _cache_set(cache_key, out)
    return out


def get_place_details(place_id: str) -> dict[str, Any] | None:
    """Fetch place details and photos by place_id."""
    api_key = _get_api_key()
    if not api_key or not place_id:
        return None

    cache_key = f"details:{place_id}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    try:
        with httpx.Client(timeout=15.0) as client:
            r = client.get(
                f"{BASE_URL}/details/json",
                params={"place_id": place_id, "key": api_key, "fields": "name,rating,user_ratings_total,formatted_address,geometry,photos"},
            )
            r.raise_for_status()
            data = r.json()
    except Exception:
        return None

    if data.get("status") != "OK":
        return None

    result = data.get("result") or {}
    geo = (result.get("geometry") or {}).get("location") or {}
    photos = (result.get("photos") or [])[:3]
    photo_refs = [x.get("photo_reference") for x in photos if x.get("photo_reference")]
    out = {
        "name": result.get("name") or "",
        "rating": result.get("rating"),
        "user_ratings_total": result.get("user_ratings_total"),
        "formatted_address": result.get("formatted_address") or "",
        "lat": geo.get("lat"),
        "lng": geo.get("lng"),
        "place_id": place_id,
        "photo_references": photo_refs,
    }
    _cache_set(cache_key, out)
    return out


# Minimum rating and review count for itinerary enrichment (user requirement)
_MIN_RATING = 4.0
_MIN_REVIEWS = 100
# Base path for photo proxy (no key in URL)
_PHOTO_PROXY_BASE = "/api/google/places/photo"


def _build_photo_proxy_urls(photo_refs: list[str]) -> list[str]:
    from urllib.parse import quote_plus
    return [f"{_PHOTO_PROXY_BASE}?reference={quote_plus(r)}" for r in (photo_refs or [])[:3] if r]


def find_best_place_for_itinerary(query: str, city: str) -> dict[str, Any] | None:
    """
    Search Google Places for query in city. Return first result with rating >= 4 and reviews >= 100.
    Returns dict with name, rating, reviews, address, lat, lng, place_id, photos (proxy URLs).
    Returns None if no API key or no qualifying result.
    """
    full_query = f"{query} {city}".strip()
    results = search_places(full_query)
    for p in results:
        rating = p.get("rating")
        reviews = p.get("user_ratings_total") or 0
        if rating is None:
            continue
        if rating < _MIN_RATING or reviews < _MIN_REVIEWS:
            continue
        return {
            "name": p.get("name") or "",
            "rating": float(rating),
            "reviews": int(reviews),
            "address": p.get("formatted_address") or "",
            "lat": p.get("lat"),
            "lng": p.get("lng"),
            "place_id": p.get("place_id") or "",
            "photos": _build_photo_proxy_urls(p.get("photo_references") or []),
        }
    return None
