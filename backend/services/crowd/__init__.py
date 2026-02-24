"""
Crowd Prediction Engine: predicts crowd density and suggests best visit time.
Pure additive module; heatmap-ready hourly output.
"""
from .crowd_model import predict_crowd_score
from .crowd_service import (
    generate_daily_crowd_curve,
    recommend_best_time,
    explain_prediction,
    get_crowd_recommendation,
)

__all__ = [
    "predict_crowd_score",
    "generate_daily_crowd_curve",
    "recommend_best_time",
    "explain_prediction",
    "get_crowd_recommendation",
]
