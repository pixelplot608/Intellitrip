"""
Crowd service: daily curve, best-time recommendation, and XAI explanation.
Uses explain_decision from explainability package.
"""
from __future__ import annotations
from datetime import date

from .crowd_model import predict_crowd_score

try:
    from backend.explainability.explain import explain_decision
except ImportError:
    from explainability.explain import explain_decision

# Simple India holiday list (month-day); extend as needed.
_HOLIDAYS_MD = {"01-26", "08-15", "10-02", "12-25", "01-01", "05-01"}

_SEASONS = {
    1: "winter", 2: "winter", 3: "summer", 4: "summer", 5: "summer",
    6: "monsoon", 7: "monsoon", 8: "monsoon", 9: "monsoon",
    10: "monsoon", 11: "winter", 12: "winter",
}


def _is_holiday(d: date) -> bool:
    """True if date is in simple holiday set."""
    mmdd = f"{d.month:02d}-{d.day:02d}"
    return mmdd in _HOLIDAYS_MD


def _season(d: date) -> str:
    """Season from date month."""
    return _SEASONS.get(d.month, "summer")


def generate_daily_crowd_curve(d: date, event_factor_by_hour: dict[int, float] | None = None) -> list[float]:
    """
    Return crowd score for each hour 0–23 for the given date.
    Heatmap-ready: 24 values.
    """
    weekday = d.weekday()
    is_holiday = _is_holiday(d)
    season = _season(d)
    event_by_hour = event_factor_by_hour or {}
    curve = []
    for hour in range(24):
        ef = event_by_hour.get(hour, 0.0)
        score = predict_crowd_score(hour=hour, weekday=weekday, is_holiday=is_holiday, season=season, event_factor=ef)
        curve.append(round(score, 1))
    return curve


def recommend_best_time(curve: list[float], window_hours: int = 2) -> tuple[str, float]:
    """
    Find the contiguous time window with lowest average crowd.
    Returns (window_str, min_crowd_score) e.g. ("08:00-10:00", 28.0).
    """
    if not curve or len(curve) < 24:
        return "09:00-11:00", 0.0
    # Pad to 24
    arr = (curve + [0] * 24)[:24]
    best_start = 0
    best_avg = sum(arr[:window_hours]) / window_hours
    for start in range(24 - window_hours + 1):
        avg = sum(arr[start : start + window_hours]) / window_hours
        if avg < best_avg:
            best_avg = avg
            best_start = start
    min_in_window = min(arr[best_start : best_start + window_hours])
    start_str = f"{best_start:02d}:00"
    end_h = best_start + window_hours
    end_str = f"{end_h:02d}:00"
    return f"{start_str}-{end_str}", round(min_in_window, 1)


def explain_prediction(score: float, factors: dict) -> dict:
    """
    Use explain_decision to produce explanation and confidence.
    Returns dict with explanation, confidence, and key_factors.
    """
    out = explain_decision(prediction=score, model_type="crowd", features_used=factors, baseline=None)
    return {
        "explanation": out["explanation"],
        "confidence": out["confidence"],
        "key_factors": out["key_factors"],
    }


def get_crowd_recommendation(d: date) -> dict:
    """
    Full output: best time window, min score, hourly curve, explanation, confidence.
    """
    curve = generate_daily_crowd_curve(d)
    window_str, min_score = recommend_best_time(curve)
    # Build factors for explanation (best hour = start of best window)
    start_hour = int(window_str[:2]) if len(window_str) >= 5 else 8
    weekday = d.weekday()
    is_holiday = _is_holiday(d)
    season = _season(d)
    factors = {
        "weekday": weekday,
        "weekend": 1 if weekday >= 5 else 0,
        "is_holiday": is_holiday,
        "season": season,
        "best_start_hour": start_hour,
    }
    xai = explain_prediction(min_score, factors)
    return {
        "best_time_window": window_str,
        "min_crowd_score": int(round(min_score)),
        "hourly_curve": curve,
        "explanation": xai["explanation"],
        "confidence": round(xai["confidence"], 2),
    }
