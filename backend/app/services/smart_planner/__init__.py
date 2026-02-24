"""
Smart time-aware AI itinerary planner: duration heuristics, buffers, fatigue, regeneration.
"""
from app.services.smart_planner.duration_heuristics import get_activity_duration_minutes
from app.services.smart_planner.time_scheduler import build_timed_slots
from app.services.smart_planner.fatigue_model import compute_fatigue_score, insert_rests
from app.services.smart_planner.planner_engine import generate_smart_day_plan

__all__ = [
    "get_activity_duration_minutes",
    "build_timed_slots",
    "compute_fatigue_score",
    "insert_rests",
    "generate_smart_day_plan",
]
