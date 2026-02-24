"""Crowd score model: rule-based prediction 0-100. No external ML."""
from __future__ import annotations


def predict_crowd_score(
    hour: int,
    weekday: int,
    is_holiday: bool,
    season: str,
    event_factor: float = 0.0,
) -> float:
    """Predict crowd density score 0-100 for given hour and context."""
    base = 50.0
    score = base
    if weekday >= 5:
        score += 25
    if is_holiday:
        score += 20
    if (10 <= hour <= 13) or (17 <= hour <= 20):
        score += 30
    if 6 <= hour <= 9:
        score -= 20
    if hour >= 21 or hour <= 5:
        score -= 15
    s = (season or "").strip().lower()
    if s == "summer":
        score += 15
    elif s == "winter":
        score += 5
    elif s == "monsoon":
        score -= 10
    score += float(event_factor)
    return max(0.0, min(100.0, score))
