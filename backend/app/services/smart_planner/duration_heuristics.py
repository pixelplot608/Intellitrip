"""
Intelligent activity duration: rules + heuristics by category.
Durations adapt by popularity, travel personality (pace), crowd level, time of day.
Human-like ranges; no naive equal splits or 3–4 hour museum blocks.
"""
import random
from typing import Any

# Category → (min_minutes, max_minutes, typical). All in minutes.
DURATION_RULES: dict[str, tuple[int, int, int]] = {
    "breakfast": (45, 75, 60),
    "lunch": (60, 90, 75),
    "dinner": (60, 90, 75),
    "luxury_dining": (90, 150, 120),
    "museum_small": (60, 90, 75),
    "museum_major": (90, 150, 120),
    "park_garden": (45, 120, 75),
    "shopping": (60, 150, 90),
    "landmark_photo": (20, 45, 30),
    "temple_heritage": (45, 90, 60),
    "beach_relax": (60, 120, 90),
    "trek_outdoor": (90, 180, 120),
    "market": (45, 90, 60),
    "cafe_break": (30, 60, 45),
    "rest": (15, 30, 20),
    "sightseeing_general": (45, 90, 60),
    "evening_nightlife": (90, 180, 120),
}

# Keywords in activity title/notes → category
CATEGORY_KEYWORDS: list[tuple[list[str], str]] = [
    (["breakfast", "morning meal"], "breakfast"),
    (["lunch", "lunch break"], "lunch"),
    (["dinner", "evening meal", "dining"], "dinner"),
    (["luxury", "fine dining", "multi-course"], "luxury_dining"),
    (["museum", "gallery", "exhibition"], "museum_small"),
    (["national museum", "major museum", "salar jung", "victoria memorial"], "museum_major"),
    (["park", "garden", "lalbagh", "cubbon", "botanical"], "park_garden"),
    (["shopping", "market", "street", "commercial", "flea"], "shopping"),
    (["landmark", "photo", "india gate", "gateway", "lotus temple", "qutub"], "landmark_photo"),
    (["temple", "fort", "palace", "heritage", "monument", "red fort", "charminar"], "temple_heritage"),
    (["beach", "sunset", "water sports"], "beach_relax"),
    (["trek", "hike", "hills", "nandi", "eravikulam"], "trek_outdoor"),
    (["market", "bazaar", "chandni chowk"], "market"),
    (["cafe", "coffee", "tea", "break", "chai"], "cafe_break"),
    (["rest", "break", "buffer", "free time"], "rest"),
    (["nightlife", "club", "pub", "bar", "night market"], "evening_nightlife"),
    (["sightseeing", "tour", "visit", "explore"], "sightseeing_general"),
]


def _classify_activity(activity_name: str, notes: str = "") -> str:
    """Map activity text to a duration category."""
    text = f"{(activity_name or '').lower()} {(notes or '').lower()}"
    for keywords, category in CATEGORY_KEYWORDS:
        if any(kw in text for kw in keywords):
            return category
    return "sightseeing_general"


def _modifier_from_popularity(popularity: str) -> float:
    """High popularity → slightly longer (more to see)."""
    if popularity == "high":
        return 1.15
    if popularity == "low":
        return 0.9
    return 1.0


def _modifier_from_pace(travel_style: str) -> float:
    """Budget/fast = shorter, premium = longer."""
    if travel_style == "budget":
        return 0.85
    if travel_style == "premium":
        return 1.1
    return 1.0


def _modifier_from_crowd(crowd_level: str) -> float:
    """High crowd → longer (queues, slower movement)."""
    if crowd_level == "high":
        return 1.2
    if crowd_level == "low":
        return 0.95
    return 1.0


def _modifier_from_time_of_day(hour: int) -> float:
    """Morning/evening often more relaxed; midday can be shorter due to heat."""
    if 11 <= hour <= 15:
        return 0.95  # slightly shorter in peak sun
    if hour >= 20 or hour < 8:
        return 1.05  # dinner/nightlife a bit longer
    return 1.0


def get_activity_duration_minutes(
    activity_name: str,
    notes: str = "",
    category_override: str | None = None,
    popularity: str = "medium",
    travel_style: str = "normal",
    crowd_level: str = "medium",
    start_hour: int = 10,
) -> int:
    """
    Return realistic duration in minutes for the activity.
    Uses rules + heuristics; never returns random 3–4 hour blocks for museums.
    """
    category = category_override or _classify_activity(activity_name, notes)
    rule = DURATION_RULES.get(category, DURATION_RULES["sightseeing_general"])
    lo, hi, typical = rule
    # Clamp: e.g. museum_major never exceeds 150
    if category.startswith("museum"):
        hi = min(hi, 150)
    base = typical
    mod = (
        _modifier_from_popularity(popularity)
        * _modifier_from_pace(travel_style)
        * _modifier_from_crowd(crowd_level)
        * _modifier_from_time_of_day(start_hour)
    )
    duration = int(base * mod)
    duration = max(lo, min(hi, duration))
    # Small randomness so not every same-type activity is identical (±5 min)
    jitter = random.randint(-5, 5)
    return max(10, duration + jitter)
