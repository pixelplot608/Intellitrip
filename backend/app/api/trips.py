"""
Planner trip API: save full trip on Accept Plan, get my trip, update (merge bookings).
Does not modify existing booking or itinerary endpoints.
"""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timezone

from app.database import get_db
from app.models.trip import Trip
from app.models.user import User
from app.auth_core.security import get_current_user
from app.schemas.trip import TripSaveRequest, TripFullResponse, TripMergeRequest, TripUpdateRequest, MasterTripResponse
from app.services.trip_monitor import (
    ensure_check_scheduled,
    get_status_for_api,
    get_updated_itinerary,
    get_days_adjusted,
)

router = APIRouter(prefix="/trips", tags=["trips"])


def _normalize_json_field(value):
    """Store NULL for empty/absent; ensure serializable dict/list for DB JSON columns."""
    if value is None:
        return None
    if isinstance(value, str) and value.strip().lower() in ("", "null"):
        return None
    if isinstance(value, (dict, list)) and len(value) == 0:
        return None
    if isinstance(value, (dict, list)):
        return value  # SQLAlchemy JSON will serialize
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (TypeError, ValueError):
            return None
    return None


def _trip_to_response(t: Trip) -> TripFullResponse:
    return TripFullResponse(
        id=t.id,
        user_id=t.user_id,
        destination=t.destination,
        start_date=t.start_date,
        end_date=t.end_date,
        budget=t.budget,
        interests=t.interests,
        status=t.status or "draft",
        trip_inputs=t.trip_inputs,
        itinerary_full=t.itinerary_full,
        flights=t.flights,
        hotels=t.hotels,
        trains=t.trains,
        buses=t.buses,
        metro=getattr(t, "metro", None),
        expenses=getattr(t, "expenses", None),
        created_at=t.created_at,
        updated_at=t.updated_at,
    )


@router.post("", response_model=TripFullResponse)
def save_trip(
    body: TripSaveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create or update full trip (on Accept Plan).
    If trip_id provided and belongs to user, update; else create new.
    """
    now = datetime.now(timezone.utc)
    inputs = body.trip_inputs or {}
    dest = (inputs.get("destination") or "").strip() or "Unknown"
    start_s = inputs.get("start_date")
    end_s = inputs.get("end_date")
    if not start_s or not end_s:
        start_s = start_s or "2025-01-01"
        end_s = end_s or "2025-01-01"
    try:
        start_date = datetime.strptime(str(start_s)[:10], "%Y-%m-%d").date()
        end_date = datetime.strptime(str(end_s)[:10], "%Y-%m-%d").date()
    except Exception:
        start_date = datetime.strptime("2025-01-01", "%Y-%m-%d").date()
        end_date = start_date
    budget = inputs.get("budget")
    if budget is not None:
        try:
            budget = float(budget)
        except (TypeError, ValueError):
            budget = None
    interests = inputs.get("interests")
    if isinstance(interests, str):
        interests = [s.strip() for s in interests.split(",") if s.strip()] if interests else None
    elif not isinstance(interests, list):
        interests = None

    if body.trip_id is not None:
        trip = db.query(Trip).filter(Trip.id == body.trip_id, Trip.user_id == current_user.id).first()
        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found")
        trip.destination = dest
        trip.start_date = start_date
        trip.end_date = end_date
        trip.budget = budget
        trip.interests = interests
        trip.status = body.status or "confirmed"
        trip.trip_inputs = _normalize_json_field(body.trip_inputs)
        trip.itinerary_full = _normalize_json_field(body.itinerary)
        trip.flights = _normalize_json_field(body.flights)
        trip.hotels = _normalize_json_field(body.hotels)
        trip.trains = _normalize_json_field(body.trains)
        trip.buses = _normalize_json_field(body.buses)
        if hasattr(Trip, "metro"):
            trip.metro = _normalize_json_field(getattr(body, "metro", None))
        if hasattr(Trip, "expenses"):
            trip.expenses = _normalize_json_field(getattr(body, "expenses", None))
        trip.updated_at = now
        db.commit()
        db.refresh(trip)
        return _trip_to_response(trip)

    trip = Trip(
        user_id=current_user.id,
        destination=dest,
        start_date=start_date,
        end_date=end_date,
        budget=budget,
        interests=interests,
        status=body.status or "confirmed",
        trip_inputs=_normalize_json_field(body.trip_inputs),
        itinerary_full=_normalize_json_field(body.itinerary),
        flights=_normalize_json_field(body.flights),
        hotels=_normalize_json_field(body.hotels),
        trains=_normalize_json_field(body.trains),
        buses=_normalize_json_field(body.buses),
        metro=None,
        expenses=None,
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return _trip_to_response(trip)


@router.get("/me", response_model=TripFullResponse | None)
def get_my_trip(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get current user's latest trip (for Home/Dashboard)."""
    trip = db.query(Trip).filter(Trip.user_id == current_user.id).order_by(desc(Trip.updated_at), desc(Trip.created_at)).first()
    if not trip:
        return None
    return _trip_to_response(trip)


@router.get("/monitor-status")
def get_monitor_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Live trip monitoring status. Returns alert, title, message, updated_itinerary_available.
    Triggers background check every 2h; response is from cache (<300ms).
    """
    trip = db.query(Trip).filter(Trip.user_id == current_user.id).order_by(desc(Trip.updated_at), desc(Trip.created_at)).first()
    if not trip:
        return {"alert": False, "title": "", "message": "", "updated_itinerary_available": False, "severity": "low", "days_adjusted": []}
    ensure_check_scheduled(trip.id)
    return get_status_for_api(trip.id)


@router.get("/updated-itinerary")
def get_monitor_updated_itinerary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return cached weather-adjusted itinerary for current user's latest trip, if any."""
    trip = db.query(Trip).filter(Trip.user_id == current_user.id).order_by(desc(Trip.updated_at), desc(Trip.created_at)).first()
    if not trip:
        return {"days": [], "days_adjusted": []}
    days = get_updated_itinerary(trip.id)
    days_adjusted = get_days_adjusted(trip.id)
    if not days:
        return {"days": [], "days_adjusted": []}
    return {"days": days, "days_adjusted": days_adjusted}


def _master_trip_status(trip: Trip) -> tuple[str, float]:
    """Return (trip_status, completion_percentage)."""
    flights = trip.flights or []
    hotels = trip.hotels or []
    trains = trip.trains or []
    buses = trip.buses or []
    has_itinerary = bool(trip.itinerary_full and len(trip.itinerary_full) > 0)
    n_bookings = len(flights) + len(hotels) + len(trains) + len(buses)
    if (trip.status or "").lower() == "completed":
        return "Completed", 100.0
    if len(flights) > 0 and len(hotels) > 0:
        return "Ready", min(100.0, 30.0 + (40 if has_itinerary else 0) + n_bookings * 5)
    if n_bookings > 0:
        return "Partially Booked", min(100.0, 20.0 + (30 if has_itinerary else 0) + n_bookings * 8)
    if has_itinerary:
        return "Planning", 25.0
    return "Planning", 0.0


@router.get("/master", response_model=MasterTripResponse)
def get_master_trip(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Unified master trip for Your Plans page.
    Returns latest trip with trip_info, itinerary, all bookings, completion_percentage, trip_status.
    """
    trip = db.query(Trip).filter(Trip.user_id == current_user.id).order_by(desc(Trip.updated_at), desc(Trip.created_at)).first()
    if not trip:
        return MasterTripResponse(
            trip_info={},
            itinerary=None,
            flights=None,
            hotels=None,
            trains=None,
            buses=None,
            metro=None,
            expenses=None,
            completion_percentage=0.0,
            trip_status="Planning",
        )
    status_label, pct = _master_trip_status(trip)
    inputs = trip.trip_inputs or {}
    trip_info = {
        "id": trip.id,
        "destination": str(trip.destination),
        "start_date": str(trip.start_date),
        "end_date": str(trip.end_date),
        "budget": trip.budget,
        "interests": trip.interests,
        "status": trip.status,
        "trip_inputs": inputs,
        "created_at": trip.created_at.isoformat() if trip.created_at else None,
        "updated_at": trip.updated_at.isoformat() if trip.updated_at else None,
    }
    return MasterTripResponse(
        trip_info=trip_info,
        itinerary=trip.itinerary_full,
        flights=trip.flights,
        hotels=trip.hotels,
        trains=trip.trains,
        buses=trip.buses,
        metro=getattr(trip, "metro", None),
        expenses=getattr(trip, "expenses", None),
        completion_percentage=round(pct, 1),
        trip_status=status_label,
    )


@router.post("/update", response_model=TripFullResponse)
def update_latest_trip(
    body: TripUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update latest active trip (master plan auto-save).
    If no trip exists, creates a minimal one. Only provided fields are updated/merged.
    """
    now = datetime.now(timezone.utc)
    trip = db.query(Trip).filter(Trip.user_id == current_user.id).order_by(desc(Trip.updated_at), desc(Trip.created_at)).first()
    if not trip:
        trip = Trip(
            user_id=current_user.id,
            destination="Unknown",
            start_date=datetime.strptime("2025-01-01", "%Y-%m-%d").date(),
            end_date=datetime.strptime("2025-01-01", "%Y-%m-%d").date(),
            budget=None,
            interests=None,
            status="draft",
            trip_inputs=None,
            itinerary_full=None,
            flights=None,
            hotels=None,
            trains=None,
            buses=None,
            metro=None,
            expenses=None,
        )
        db.add(trip)
        db.commit()
        db.refresh(trip)
    if body.trip_inputs is not None:
        trip.trip_inputs = _normalize_json_field(body.trip_inputs)
        if isinstance(trip.trip_inputs, dict):
            dest = (trip.trip_inputs.get("destination") or "").strip() or trip.destination
            trip.destination = dest
            for key, parser in [("start_date", lambda x: datetime.strptime(str(x)[:10], "%Y-%m-%d").date()), ("end_date", lambda x: datetime.strptime(str(x)[:10], "%Y-%m-%d").date())]:
                val = trip.trip_inputs.get(key)
                if val:
                    try:
                        setattr(trip, key, parser(val))
                    except Exception:
                        pass
            b = trip.trip_inputs.get("budget")
            if b is not None:
                try:
                    trip.budget = float(b)
                except (TypeError, ValueError):
                    pass
    if body.itinerary is not None:
        trip.itinerary_full = _normalize_json_field(body.itinerary)
    if body.flights is not None:
        trip.flights = _normalize_json_field(body.flights)
    if body.hotels is not None:
        trip.hotels = _normalize_json_field(body.hotels)
    if body.trains is not None:
        trip.trains = _normalize_json_field(body.trains)
    if body.buses is not None:
        trip.buses = _normalize_json_field(body.buses)
    if body.metro is not None:
        trip.metro = _normalize_json_field(body.metro)
    if body.expenses is not None:
        trip.expenses = _normalize_json_field(body.expenses)
    if body.status is not None:
        trip.status = body.status
    trip.updated_at = now
    db.commit()
    db.refresh(trip)
    return _trip_to_response(trip)


@router.get("/{trip_id}", response_model=TripFullResponse)
def get_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get one trip by id (must belong to current user)."""
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return _trip_to_response(trip)


@router.patch("/{trip_id}", response_model=TripFullResponse)
def update_trip(
    trip_id: int,
    body: TripMergeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Merge booking data into trip (e.g. after flight/hotel confirm).
    Appends provided lists to existing; does not replace entire arrays.
    """
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    now = datetime.now(timezone.utc)
    if body.flights is not None:
        existing = list(trip.flights or [])
        existing.extend(body.flights)
        trip.flights = existing
    if body.hotels is not None:
        existing = list(trip.hotels or [])
        existing.extend(body.hotels)
        trip.hotels = existing
    if body.trains is not None:
        existing = list(trip.trains or [])
        existing.extend(body.trains)
        trip.trains = existing
    if body.buses is not None:
        existing = list(trip.buses or [])
        existing.extend(body.buses)
        trip.buses = existing
    if body.metro is not None:
        existing = list(trip.metro or [])
        existing.extend(body.metro)
        trip.metro = existing
    if body.expenses is not None:
        existing = list(trip.expenses or [])
        existing.extend(body.expenses)
        trip.expenses = existing
    trip.updated_at = now
    db.commit()
    db.refresh(trip)
    return _trip_to_response(trip)
