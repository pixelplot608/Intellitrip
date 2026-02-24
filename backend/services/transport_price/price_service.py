"""
Transport price service: best booking window and XAI explanation.
"""
from __future__ import annotations

from .price_model import predict_price_trend

try:
    from backend.explainability.explain import explain_decision
except ImportError:
    from explainability.explain import explain_decision


def estimate_best_booking_window() -> str:
    """Return recommended days-before-departure range (cheapest window)."""
    return "50-65 days before departure"


def explain_price_prediction(
    trend: str,
    confidence: float,
    factors: dict,
) -> dict:
    """
    Use explain_decision for price prediction explanation.
    Returns dict with explanation and key_factors.
    """
    # Map trend to a numeric "prediction" for explain_decision (e.g. 1=rise, 0=stable, -1=drop)
    pred_map = {"rise": 1.0, "drop": -1.0, "stable": 0.0}
    prediction = pred_map.get(trend, 0.0)
    out = explain_decision(
        prediction=prediction,
        model_type="price",
        features_used=factors,
        baseline=0.0,
    )
    return {
        "explanation": out["explanation"],
        "confidence": out["confidence"],
        "key_factors": out["key_factors"],
    }


def get_price_recommendation(
    days_before_departure: int,
    demand_level: float,
    season: str,
) -> dict:
    """
    Full output: recommended window, trend, confidence, explanation.
    """
    result = predict_price_trend(days_before_departure, demand_level, season)
    window = estimate_best_booking_window()
    factors = {
        "days_before_departure": days_before_departure,
        "demand_level": demand_level,
        "season": season,
        "price_factor": result["price_factor"],
    }
    xai = explain_price_prediction(result["trend"], result["confidence"], factors)
    trend = result["trend"]
    if trend == "rise":
        explanation = "Prices likely to rise due to high demand and peak season."
    elif trend == "drop":
        explanation = "Prices likely to drop or stay low; booking in the recommended window is favourable."
    else:
        explanation = xai["explanation"]
    return {
        "recommended_booking_window": window,
        "trend": trend,
        "confidence": round(result["confidence"], 2),
        "explanation": explanation,
    }
