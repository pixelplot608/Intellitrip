"""Transport price trend model: rule-based. No heavy ML."""
from __future__ import annotations


def predict_price_trend(
    days_before_departure: int,
    demand_level: float,
    season: str,
) -> dict:
    """Predict trend (rise/drop/stable), price_factor, confidence."""
    price_factor = 1.0
    trend = "stable"
    if 50 <= days_before_departure <= 70:
        price_factor *= 0.85
        trend = "drop"
    elif days_before_departure <= 10:
        price_factor *= 1.30
        trend = "rise"
    if demand_level > 0.7:
        price_factor *= 1.15
        trend = "rise"
    elif demand_level < 0.3:
        price_factor *= 0.90
        trend = "drop"
    s = (season or "").strip().lower()
    if s == "peak":
        price_factor *= 1.20
        if trend == "stable":
            trend = "rise"
    elif s == "off":
        price_factor *= 0.90
        if trend == "stable":
            trend = "drop"
    signals = 0
    if 50 <= days_before_departure <= 70 or days_before_departure <= 10:
        signals += 1
    if demand_level > 0.7 or demand_level < 0.3:
        signals += 1
    if s in ("peak", "off"):
        signals += 1
    confidence = min(0.95, 0.70 + 0.08 * signals)
    return {"trend": trend, "price_factor": round(price_factor, 4), "confidence": round(confidence, 4)}
