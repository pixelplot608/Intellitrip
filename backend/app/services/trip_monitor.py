"""
Lightweight trip monitoring: weather (and optional crowd) every 2 hours.
Runs in background; does not block. Caches result for fast API response (<300ms).
"""
from __future__ import annotations
import time
import threading
from datetime import date, timedelta
from copy import deepcopy

from app.database import SessionLocal
from app.models.trip import Trip
from app.services.itinerary_data import get_coordinates
from app.services.weather_service import get_weather
from app.services.dynamic_scheduler import adjust_itinerary_for_weather

# Cache: trip_id -> { last_run_ts, change_detected, reason, severity, suggested_action, title, message,
#                      updated_itinerary, days_adjusted, updated_itinerary_available }
_cache: dict[int, dict] = {}
_cache_lock = threading.Lock()

CACHE_TTL_SECONDS = 2 * 60 * 60  # 2 hours
RAIN_MM_THRESHOLD = 5.0
CROWD_THRESHOLD = 75  # mock: above this = high crowd


def _days_between(start: date, end: date) -> int:
    if end < start:
        return 0
    return (end - start).days + 1


def _run_check_for_trip(trip_id: int) -> None:
    """Run monitor for one trip and update cache. Uses its own DB session."""
    db = SessionLocal()
    try:
        trip = db.query(Trip).filter(Trip.id == trip_id).first()
        if not trip or not trip.itinerary_full:
            with _cache_lock:
                _cache[trip_id] = {
                    "last_run_ts": time.time(),
                    "change_detected": False,
                    "reason": "",
                    "severity": "low",
                    "suggested_action": "",
                    "title": "",
                    "message": "",
                    "updated_itinerary": None,
                    "days_adjusted": [],
                    "updated_itinerary_available": False,
                }
            return

        dest = (trip.destination or "").strip()
        coords = get_coordinates(dest)
        if not coords:
            with _cache_lock:
                _cache[trip_id] = {
                    "last_run_ts": time.time(),
                    "change_detected": False,
                    "reason": "",
                    "severity": "low",
                    "suggested_action": "",
                    "title": "",
                    "message": "",
                    "updated_itinerary": None,
                    "days_adjusted": [],
                    "updated_itinerary_available": False,
                }
            return

        lat, lon = coords
        num_days = _days_between(trip.start_date, trip.end_date)
        num_days = min(max(num_days, 1), 16)
        weather_res = get_weather(lat, lon, days=num_days)
        daily = (weather_res or {}).get("daily") or {}
        times = daily.get("time") or []
        precip_list = daily.get("precipitation_sum") or []

        change_detected = False
        reason = ""
        severity = "low"
        suggested_action = ""
        title = ""
        message = ""
        days_with_rain: list[int] = []

        for i, (t_str, precip) in enumerate(zip(times, precip_list)):
            if i >= num_days:
                break
            try:
                p = float(precip) if precip is not None else 0.0
            except (TypeError, ValueError):
                p = 0.0
            if p >= RAIN_MM_THRESHOLD:
                change_detected = True
                days_with_rain.append(i + 1)
                if not reason:
                    reason = "Rain expected on trip days."
                    severity = "high" if p >= 15.0 else "medium"
                    suggested_action = "modify_itinerary"
                    date_str = str(t_str)[:10] if t_str else "trip day"
                    title = "Weather Alert"
                    message = f"Rain expected ({p:.0f} mm) around {date_str}. We adjusted your itinerary with indoor alternatives."

        # Optional: simple mock crowd (e.g. weekend = higher)
        # Skipping for minimal implementation; can add: if weekend and not change_detected: change_detected = True, reason = "High crowd expected", etc.

        updated_itinerary = None
        if change_detected and suggested_action == "modify_itinerary":
            updated_itinerary, adjusted_days = auto_adjust_itinerary(trip, reason, weather_res, daily, times, precip_list, num_days)
            if adjusted_days:
                days_with_rain = adjusted_days

        with _cache_lock:
            _cache[trip_id] = {
                "last_run_ts": time.time(),
                "change_detected": change_detected,
                "reason": reason,
                "severity": severity,
                "suggested_action": suggested_action,
                "title": title,
                "message": message,
                "updated_itinerary": updated_itinerary,
                "days_adjusted": days_with_rain,
                "updated_itinerary_available": updated_itinerary is not None,
            }
    finally:
        db.close()


def auto_adjust_itinerary(trip: Trip, reason: str, weather_res: dict | None, daily: dict, times: list, precip_list: list, num_days: int):
    """
    Replace outdoor activities with indoor alternatives for days with rain.
    Keeps same user inputs, transport, hotel. Does not delete existing itinerary.
    Returns (updated_days_list, list of day numbers that were adjusted).
    """
    days = list(trip.itinerary_full or [])
    if not days:
        return None, []

    # Build weather_forecast per day so adjust_itinerary_for_weather can use it
    days_with_forecast = []
    for i, day in enumerate(days):
        if i >= len(times):
            days_with_forecast.append(deepcopy(day))
            continue
        day_copy = deepcopy(day)
        precip = 0.0
        if i < len(precip_list) and precip_list[i] is not None:
            try:
                precip = float(precip_list[i])
            except (TypeError, ValueError):
                pass
        day_copy["weather_forecast"] = {
            "date": times[i] if i < len(times) else "",
            "precipitation_sum": precip,
            "temperature_2m_max": None,
            "temperature_2m_min": None,
        }
        activities = day_copy.get("activities") or []
        for a in activities:
            if isinstance(a, dict) and "notes" not in a:
                a["notes"] = a.get("type") or "outdoor"
        day_copy["activities"] = activities
        days_with_forecast.append(day_copy)
    days = days_with_forecast

    adjusted = adjust_itinerary_for_weather(days)
    adjusted_day_numbers = []
    for i, (orig, adj) in enumerate(zip(days, adjusted)):
        if orig != adj:
            adjusted_day_numbers.append(i + 1)
    return adjusted, adjusted_day_numbers


def get_monitor_result(trip_id: int) -> dict:
    """
    Return structure for internal use:
    change_detected, reason, severity, suggested_action, title, message,
    updated_itinerary_available, updated_itinerary, days_adjusted.
    """
    with _cache_lock:
        entry = _cache.get(trip_id)
    if not entry:
        return {
            "change_detected": False,
            "reason": "",
            "severity": "low",
            "suggested_action": "",
            "title": "",
            "message": "",
            "updated_itinerary_available": False,
            "updated_itinerary": None,
            "days_adjusted": [],
        }
    return {
        "change_detected": entry.get("change_detected", False),
        "reason": entry.get("reason", ""),
        "severity": entry.get("severity", "low"),
        "suggested_action": entry.get("suggested_action", ""),
        "title": entry.get("title", ""),
        "message": entry.get("message", ""),
        "updated_itinerary_available": entry.get("updated_itinerary_available", False),
        "updated_itinerary": entry.get("updated_itinerary"),
        "days_adjusted": entry.get("days_adjusted", []),
    }


def get_status_for_api(trip_id: int) -> dict:
    """
    Returns: alert (bool), title, message, updated_itinerary_available (bool).
    Safe for GET /api/trip/monitor-status; under 300ms (cache read only).
    """
    r = get_monitor_result(trip_id)
    return {
        "alert": r["change_detected"],
        "title": r["title"] or "Weather Alert",
        "message": r["message"] or (r["reason"] or "Conditions changed. Check your plan."),
        "updated_itinerary_available": r["updated_itinerary_available"],
        "severity": r["severity"],
        "days_adjusted": r["days_adjusted"],
    }


def ensure_check_scheduled(trip_id: int) -> None:
    """
    If cache is missing or older than CACHE_TTL_SECONDS, start background run.
    Call this from GET monitor-status; response returns immediately from cache.
    """
    now = time.time()
    with _cache_lock:
        entry = _cache.get(trip_id)
        last = entry.get("last_run_ts", 0) if entry else 0
        if now - last >= CACHE_TTL_SECONDS or entry is None:
            # Start background check (do not block)
            t = threading.Thread(target=_run_check_for_trip, args=(trip_id,), daemon=True)
            t.start()
            # If we had no cache, we could return default; next poll will get result.
            return
    return


def get_updated_itinerary(trip_id: int) -> list[dict] | None:
    """Return cached updated itinerary for trip_id, or None."""
    r = get_monitor_result(trip_id)
    return r.get("updated_itinerary")


def get_days_adjusted(trip_id: int) -> list[int]:
    """Return day numbers (1-based) that were adjusted for weather."""
    r = get_monitor_result(trip_id)
    return r.get("days_adjusted") or []
