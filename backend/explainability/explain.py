"""
Explainable AI: human-readable explanation, confidence, and key factors for any prediction.
Pure Python, no heavy dependencies. Fast and reusable across modules.
"""
from __future__ import annotations


def explain_decision(
    prediction: float,
    model_type: str,
    features_used: dict,
    baseline: float | None = None,
) -> dict:
    """
    Build a standard XAI response for a single prediction.

    Args:
        prediction: The model's predicted value (score, price, etc.).
        model_type: One of "crowd", "price", "hotel", or other; drives explanation template.
        features_used: Dict of feature name -> value (numeric or str). Used for key_factors.
        baseline: Optional reference value; if provided, confidence is derived from relative deviation.

    Returns:
        Dict with keys: prediction, confidence (0-1), explanation (str), key_factors (list[str]).
    """
    confidence = _compute_confidence(prediction, baseline)
    key_factors = _extract_key_factors(features_used)
    explanation = _build_explanation(model_type, prediction, key_factors)
    return {
        "prediction": prediction,
        "confidence": round(confidence, 4),
        "explanation": explanation,
        "key_factors": key_factors,
    }


def _compute_confidence(prediction: float, baseline: float | None) -> float:
    """Confidence 0-1: from baseline deviation if given, else default 0.75."""
    if baseline is None:
        return 0.75
    denom = baseline + 1e-6
    raw = abs(prediction - baseline) / denom
    return min(1.0, float(raw))


def _extract_key_factors(features_used: dict) -> list[str]:
    """Top 3 factors by magnitude (numeric) or up to 3 highest-weight indicators (e.g. bool/str)."""
    if not features_used:
        return []

    # Numeric: sort by absolute value descending, take top 3
    numeric = []
    non_numeric = []
    for k, v in features_used.items():
        if v is None:
            continue
        if isinstance(v, (int, float)):
            numeric.append((k, abs(float(v))))
        else:
            non_numeric.append((k, v))

    factors: list[str] = []
    if numeric:
        numeric.sort(key=lambda x: x[1], reverse=True)
        for name, _ in numeric[:3]:
            val = features_used[name]
            factors.append(f"{name}={val}")
    # If fewer than 3 from numeric, add non-numeric as indicators (e.g. "weekend=True")
    for name, val in non_numeric[: 3 - len(factors)]:
        factors.append(f"{name}={val}")

    return factors[:3]


def _build_explanation(model_type: str, prediction: float, key_factors: list[str]) -> str:
    """Human-readable explanation based on model_type."""
    factors_phrase = ", ".join(key_factors) if key_factors else "available inputs"
    model_type = (model_type or "").strip().lower()

    if model_type == "crowd":
        return f"Crowd score is {prediction:.0f} mainly due to {factors_phrase}."
    if model_type == "price":
        return f"Price trend suggests {prediction:.2f} because of {factors_phrase}."
    if model_type == "hotel":
        return f"Hotel recommended due to {factors_phrase}."
    # Generic fallback
    return f"Prediction {prediction} based on {factors_phrase}."
