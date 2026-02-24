"""
Crowd prediction for itinerary: score 0-100 per hour, best time window, explanation, confidence.
Heatmap-ready 24-value array. Morning low, peak high, weekend higher. New module only.
"""
from __future__ import annotations
from datetime import date

_HOLIDAYS_MD = {"01-26", "08-15", "10-02", "12-25", "01-01", "05-01"}


def predict_crowd_score(hour: int, weekday: int, is_holiday: bool) -> float:
    """Score 0-100. Morning (6-9) low; peak (10-13, 17-20) high; weekend higher."""
    base = 45.0
    if 6 <= hour <= 9:
        base -= 18
    if (10 <= hour <= 13) or (17 <= hour <= 20):
        base += 28
    if hour >= 21 or hour <= 5:
        base -= 12
    if weekday >= 5:
        base += 22
    if is_holiday:
        base += 18
    return max(0.0, min(100.0, base))


def get_crowd_for_date(d: date) -> dict:
    """
    Return crowd data for a given date: hourly curve, best window, explanation, confidence.
    Heatmap-ready: hourly_curve has 24 values (hours 0-23).
    """
    weekday = d.weekday()
    is_holiday = f"{d.month:02d}-{d.day:02d}" in _HOLIDAYS_MD
    curve = [round(predict_crowd_score(h, weekday, is_holiday), 1) for h in range(24)]
    # Best 2h window: lowest average
    best_start = 0
    best_avg = sum(curve[:2]) / 2
    for start in range(23):
        avg = (curve[start] + curve[start + 1]) / 2
        if avg < best_avg:
            best_avg = avg
            best_start = start
    window = f"{best_start:02d}:00-{best_start + 2:02d}:00"
    min_score = min(curve[best_start], curve[best_start + 1])
    explanation = (
        f"Best visit window {window} (crowd score {min_score:.0f}). "
        "Morning hours typically have lower crowd; peak 10-13 and 17-20 are busier."
    )
    if weekday >= 5 or is_holiday:
        explanation += " Weekend/holiday increases crowd."
    confidence = 0.78 if (weekday < 5 and not is_holiday) else 0.82
    return {
        "hourly_curve": curve,
        "best_time_window": window,
        "min_crowd_score": int(round(min_score)),
        "explanation": explanation,
        "confidence": round(confidence, 2),
    }
