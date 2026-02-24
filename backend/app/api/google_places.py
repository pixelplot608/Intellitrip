"""
Google Places API routes: search and photo proxy (key never sent to frontend).
"""
from urllib.parse import quote_plus, unquote_plus

import httpx
from fastapi import APIRouter, Query
from fastapi.responses import Response

from app.services import google_places as gp

router = APIRouter(prefix="/google/places", tags=["google-places"])


@router.get("/search")
def get_places_search(query: str = Query(..., min_length=1)):
    """
    GET /api/google/places/search?query=STRING
    Returns list of places with name, rating, reviews, address, lat, lng, photos.
    Photos are backend proxy URLs so the API key is not exposed.
    On API/key failure returns [].
    """
    raw = gp.search_places(query.strip())
    base = "/api/google/places/photo"
    out = []
    for p in raw:
        photo_refs = p.get("photo_references") or []
        photos = [f"{base}?reference={quote_plus(ref)}" for ref in photo_refs[:3] if ref]
        out.append({
            "name": p.get("name") or "",
            "rating": p.get("rating"),
            "reviews": p.get("user_ratings_total"),
            "address": p.get("formatted_address") or "",
            "lat": p.get("lat"),
            "lng": p.get("lng"),
            "place_id": p.get("place_id") or "",
            "photos": photos,
        })
    return out


@router.get("/photo")
def get_place_photo_proxy(reference: str = Query(..., min_length=1)):
    """
    Proxy for place photos. Fetches image from Google server-side and streams to client.
    API key is never sent to the frontend.
    """
    ref = unquote_plus(reference).strip()
    if not ref:
        return Response(status_code=400)
    url = gp.get_photo_url(ref)
    if not url:
        return Response(status_code=404)
    try:
        with httpx.Client(follow_redirects=True, timeout=15.0) as client:
            r = client.get(url)
            r.raise_for_status()
            return Response(
                content=r.content,
                status_code=200,
                media_type=r.headers.get("content-type", "image/jpeg"),
            )
    except Exception:
        return Response(status_code=502)
