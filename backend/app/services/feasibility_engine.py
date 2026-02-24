"""
Budget Validation + Feasibility Engine.
Validates budget BEFORE any itinerary generation. Never generates unrealistic plans.
Uses India-based cost averages. Supports optional user_profile for personalization.
"""
import math
from typing import Any

# ---------------------------------------------------------------------------
# INDIA REALISTIC COST MODEL (INR) – fixed averages per spec
# ---------------------------------------------------------------------------

# Transport per person (round-trip to destination)
TRANSPORT_LOCAL = 500
TRANSPORT_INTERCITY = 1200
TRANSPORT_FLIGHT = 4000

# Stay per room per night (baselines; profile can scale)
STAY_BUDGET = 1200
STAY_STANDARD = 2500
STAY_LUXURY_MULTIPLIER = 2.2
FAMILY_OR_KIDS_ROOM_MULTIPLIER = 1.25

# Food per person per day
FOOD_BUDGET = 400
FOOD_STANDARD = 700

# Local travel + tickets per person per day
LOCAL_PER_PERSON_PER_DAY = 300

# Destination type / trip_type: "local" | "intercity" | "flight" (maps to transport choice)
DESTINATION_TYPES = ("local", "intercity", "flight")

# Canonical single-value food and local (per spec)
FOOD_PER_PERSON_PER_DAY = 400
LOCAL_PER_PERSON_PER_DAY = 300

# Standard suggestions when budget is not_practical (exact copy for UI)
NOT_PRACTICAL_SUGGESTIONS = [
    "Reduce number of days",
    "Reduce number of travelers",
    "Increase budget",
    "Choose a nearby destination",
    "Travel off-season",
]
NOT_PRACTICAL_MESSAGE = "Your current budget may be too low for this trip."


def estimate_trip_cost(
    days: int,
    travelers: int,
    trip_type: str = "intercity",
) -> dict[str, Any]:
    """
    Canonical cost estimation: India averages.
    rooms_needed = ceil(travelers / 2)
    transport_total = transport_per_person * travelers
    stay_total = stay_per_room * days * rooms_needed
    food_total = food_per_person_per_day * travelers * days
    local_total = local_per_person_per_day * travelers * days
    total_cost = transport_total + stay_total + food_total + local_total
    Returns: { total_cost, breakdown: { transport, stay, food, local } }
    """
    days = max(1, days)
    travelers = max(1, travelers)
    t = (trip_type or "intercity").strip().lower()
    if t not in DESTINATION_TYPES:
        t = "intercity"
    transport_pp = TRANSPORT_LOCAL if t == "local" else (TRANSPORT_FLIGHT if t == "flight" else TRANSPORT_INTERCITY)
    stay_per_room = STAY_STANDARD  # 2500
    rooms_needed = math.ceil(travelers / 2)
    transport_total = round(transport_pp * travelers, 0)
    stay_total = round(stay_per_room * days * rooms_needed, 0)
    food_total = round(FOOD_PER_PERSON_PER_DAY * travelers * days, 0)
    local_total = round(LOCAL_PER_PERSON_PER_DAY * travelers * days, 0)
    total_cost = transport_total + stay_total + food_total + local_total
    return {
        "total_cost": total_cost,
        "breakdown": {
            "transport": transport_total,
            "stay": stay_total,
            "food": food_total,
            "local": local_total,
        },
    }


def _estimate_trip_cost_legacy(
    days: int,
    travelers: int,
    destination_type: str,
    travel_style: str = "standard",
) -> float:
    """
    Estimate total trip cost (INR) using fixed India averages.
    rooms_needed = ceil(travelers / 2)
    total = (transport_pp * travelers) + (stay * days * rooms) + (food_ppd * travelers * days) + (local_ppd * travelers * days)
    """
    days = max(1, days)
    travelers = max(1, travelers)
    dest = (destination_type or "intercity").strip().lower()
    if dest not in DESTINATION_TYPES:
        dest = "intercity"
    style = (travel_style or "standard").strip().lower()
    if style not in ("budget", "standard"):
        style = "standard"

    transport_pp = TRANSPORT_LOCAL if dest == "local" else (TRANSPORT_FLIGHT if dest == "flight" else TRANSPORT_INTERCITY)
    stay_per_room = STAY_BUDGET if style == "budget" else STAY_STANDARD
    food_ppd = FOOD_BUDGET if style == "budget" else FOOD_STANDARD

    rooms_needed = math.ceil(travelers / 2)
    transport = transport_pp * travelers
    stay = stay_per_room * days * rooms_needed
    food = food_ppd * travelers * days
    local = LOCAL_PER_PERSON_PER_DAY * travelers * days
    total = transport + stay + food + local
    return round(total, 0)


def estimate_trip_cost_breakdown(
    days: int,
    travelers: int,
    destination_type: str,
    travel_style: str = "standard",
    user_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Same as estimate_trip_cost but returns breakdown. Uses user_profile for stay/group adjustments."""
    days = max(1, days)
    travelers = max(1, travelers)
    dest = (destination_type or "intercity").strip().lower()
    if dest not in DESTINATION_TYPES:
        dest = "intercity"
    style = (travel_style or "standard").strip().lower()
    if style not in ("budget", "standard"):
        style = "standard"

    transport_pp = TRANSPORT_LOCAL if dest == "local" else (TRANSPORT_FLIGHT if dest == "flight" else TRANSPORT_INTERCITY)
    stay_per_room = STAY_BUDGET if style == "budget" else STAY_STANDARD
    food_ppd = FOOD_BUDGET if style == "budget" else FOOD_STANDARD

    if user_profile:
        traits = user_profile.get("derived_traits") or {}
        stay_type_raw = (user_profile.get("stay_type") or "").lower()
        travel_group = (user_profile.get("travel_group") or "").lower()
        budget_sens = (traits.get("budget_sensitivity") or "").lower()
        if "luxury" in stay_type_raw or budget_sens == "low":
            stay_per_room = round(STAY_STANDARD * STAY_LUXURY_MULTIPLIER, 0)
        elif budget_sens == "high" or "budget" in stay_type_raw:
            stay_per_room = STAY_BUDGET
        if travel_group in ("family", "kids"):
            stay_per_room = round(stay_per_room * FAMILY_OR_KIDS_ROOM_MULTIPLIER, 0)

    rooms_needed = math.ceil(travelers / 2)
    transport = round(transport_pp * travelers, 0)
    stay = round(stay_per_room * days * rooms_needed, 0)
    food = round(food_ppd * travelers * days, 0)
    local = round(LOCAL_PER_PERSON_PER_DAY * travelers * days, 0)
    total = transport + stay + food + local
    return {
        "transport": transport,
        "stay": stay,
        "food": food,
        "local": local,
        "total": total,
        "total_estimated": total,
    }


def check_feasibility(budget: float, estimated_cost: float) -> str:
    """
    Mandatory check BEFORE generating itinerary.
    feasible: budget >= estimated_cost
    tight: budget >= 0.7 * estimated_cost
    not_practical: budget < 0.7 * estimated_cost  → DO NOT generate itinerary
    """
    if budget <= 0 or estimated_cost <= 0:
        return "not_practical"
    if budget >= estimated_cost:
        return "feasible"
    if budget >= 0.7 * estimated_cost:
        return "tight"
    return "not_practical"


def get_suggestions(
    budget: float,
    estimated_cost: float,
    num_days: int,
    num_travelers: int,
    destination: str,
    user_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Smart suggestion engine when status is not_practical.
    Uses destination_vibe + primary_motive when user_profile provided for intelligent alternatives.
    """
    min_budget = max(budget, round(estimated_cost * 0.85, -2))
    suggested_days = max(1, int(num_days * 0.7) or 1) if num_days > 1 else None
    suggested_travelers = num_travelers - 1 if num_travelers > 1 else None
    dest_lower = (destination or "").strip().lower()
    vibe = ((user_profile or {}).get("destination_vibe") or "").lower()
    motive = ((user_profile or {}).get("primary_motive") or "").lower()

    if vibe or motive:
        alt_by_vibe: dict[str, tuple[str, str]] = {
            "beaches": ("North Goa or Gokarna — affordable coastal", "goa"),
            "mountains": ("Ooty or Coorg — tier-2 hill stations", "kerala"),
            "forests": ("Wayanad or Chikmagalur — nature on budget", "karnataka"),
            "cities": ("Pune or Mysuru — emerging cities", "bangalore"),
            "villages": ("Homestays in Kerala or Karnataka", "kerala"),
            "desert": ("Rajasthan by train — Jodhpur", "delhi"),
        }
        key = vibe if vibe in alt_by_vibe else next((k for k in alt_by_vibe if k in vibe), None)
        if key:
            alt_tuple = alt_by_vibe[key]
        else:
            alt_tuple = None
    else:
        cheaper_destinations: dict[str, tuple[str, str]] = {
            "kerala": ("Kochi or Munnar (shorter circuit)", "munnar"),
            "goa": ("North Goa beaches (budget stays)", "goa"),
            "karnataka": ("Mysuru — culture & food within budget", "bangalore"),
            "bangalore": ("Mysuru — culture & food within budget", "bangalore"),
            "chennai": ("Mahabalipuram (coast + culture)", "chennai"),
            "delhi": ("Delhi NCR + Agra by train", "delhi"),
            "hyderabad": ("Hyderabad (heritage + food)", "hyderabad"),
            "munnar": ("Munnar (nature & tea)", "munnar"),
        }
        alt_tuple = cheaper_destinations.get(dest_lower)

    alternative_destination = alt_tuple[0] if alt_tuple else None
    alternative_destination_key = alt_tuple[1] if alt_tuple else None
    return {
        "minimum_budget": min_budget,
        "suggested_days": suggested_days,
        "suggested_travelers": suggested_travelers,
        "alternative_destination": alternative_destination,
        "alternative_destination_key": alternative_destination_key,
        "tips": [
            "Consider reducing the number of days to bring the trip within a comfortable budget.",
            "Traveling by train or bus instead of flight can significantly cut transport cost.",
            "Off-season travel (e.g. monsoon or early summer) often has better rates for stays.",
            "Choosing budget stays and local eateries helps stretch your budget further.",
        ],
    }


def _warning_message_not_practical(
    budget: float,
    estimated_cost: float,
    num_days: int,
    num_travelers: int,
    destination: str,
    suggestions: dict[str, Any],
) -> str:
    """Friendly explanation. Never say Impossible / Invalid / Budget too low."""
    min_b = suggestions.get("minimum_budget", estimated_cost)
    return (
        f"The current budget may be challenging for this plan. "
        f"For {num_days} day(s) with {num_travelers} traveler(s) to {destination.title()}, "
        f"a more realistic budget would be around ₹{min_b:,.0f}. "
        "You can try reducing days or travelers, choosing train over flight, or exploring a shorter circuit—we’re here to help you find a plan that works."
    )


def _warning_message_tight(budget: float, estimated_cost: float) -> str:
    return (
        f"Your budget of ₹{budget:,.0f} is a bit tight for an estimated ₹{estimated_cost:,.0f}. "
        "This plan is optimized for your budget—stick to budget stays and local food to make it work."
    )


def _warning_message_feasible() -> str:
    return "Your budget looks good for this trip. Below are some savings tips to make the most of it."


def get_savings_tips(travel_style: str, budget_status: str) -> list[str]:
    """Savings tips when feasible or tight."""
    tips = [
        "Book transport and stays in advance for better rates.",
        "Prefer local transport and shared cabs for short distances.",
        "Try local eateries and street food for authentic and affordable meals.",
    ]
    if travel_style != "budget":
        tips.append("Consider mid-range stays; they often offer the best value.")
    if budget_status == "tight":
        tips.append("This plan is optimized for your budget.")
    return tips


def build_ui_changes(
    budget: float,
    cost_breakdown: dict[str, Any],
    budget_status: str,
    num_days: int,
    num_travelers: int,
    destination: str,
    travel_style: str,
    suggestions: dict[str, Any] | None = None,
    user_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Build mandatory ui_changes for frontend.
    Includes: budget_status, estimated_cost, suggested_budget, adjusted_days, adjusted_travelers,
    alternative_destination, cost_breakdown (transport, stay, food, local, total), warning_message.
    """
    total = cost_breakdown.get("total", cost_breakdown.get("total_estimated", 0))
    if budget_status == "not_practical":
        sugg = suggestions or get_suggestions(
            budget, total, num_days, num_travelers, destination, user_profile
        )
        warning = _warning_message_not_practical(
            budget, total, num_days, num_travelers, destination, sugg
        )
        return {
            "budget_status": "not_practical",
            "estimated_cost": total,
            "suggested_budget": sugg.get("minimum_budget"),
            "adjusted_days": sugg.get("suggested_days"),
            "adjusted_travelers": sugg.get("suggested_travelers"),
            "alternative_destination": sugg.get("alternative_destination"),
            "alternative_destination_key": sugg.get("alternative_destination_key"),
            "cost_breakdown": {
                "transport": cost_breakdown.get("transport", 0),
                "stay": cost_breakdown.get("stay", 0),
                "food": cost_breakdown.get("food", 0),
                "local": cost_breakdown.get("local", 0),
                "total": total,
            },
            "warning_message": warning,
            "message_for_user": warning,
            "suggestions": sugg.get("tips"),
            "show_itinerary": False,
        }
    if budget_status == "tight":
        warning = _warning_message_tight(budget, total)
        return {
            "budget_status": "tight",
            "estimated_cost": total,
            "suggested_budget": None,
            "adjusted_days": None,
            "adjusted_travelers": None,
            "alternative_destination": None,
            "cost_breakdown": {
                "transport": cost_breakdown.get("transport", 0),
                "stay": cost_breakdown.get("stay", 0),
                "food": cost_breakdown.get("food", 0),
                "local": cost_breakdown.get("local", 0),
                "total": total,
            },
            "warning_message": warning,
            "message_for_user": warning,
            "suggestions": None,
            "show_itinerary": True,
        }
    warning = _warning_message_feasible()
    return {
        "budget_status": "feasible",
        "estimated_cost": total,
        "suggested_budget": None,
        "adjusted_days": None,
        "adjusted_travelers": None,
        "alternative_destination": None,
        "cost_breakdown": {
            "transport": cost_breakdown.get("transport", 0),
            "stay": cost_breakdown.get("stay", 0),
            "food": cost_breakdown.get("food", 0),
            "local": cost_breakdown.get("local", 0),
            "total": total,
        },
        "warning_message": warning,
        "message_for_user": warning,
        "suggestions": None,
        "show_itinerary": True,
    }


# ---- Legacy compatibility: map destination name to destination_type and travel_style ----
def _destination_to_type(destination: str) -> str:
    """Map destination string to local | intercity | flight for cost estimation."""
    d = (destination or "").strip().lower()
    if d in ("bangalore", "chennai", "delhi", "hyderabad"):
        return "intercity"  # typically train/bus
    return "intercity"


def estimate_minimum_cost(
    destination: str,
    num_days: int,
    num_travelers: int,
    travel_style: str,
    is_local_trip: bool = False,
) -> dict[str, Any]:
    """
    Legacy: estimate cost from destination + travel_style.
    Uses estimate_trip_cost_breakdown with destination_type derived from destination.
    """
    dest_type = "local" if is_local_trip else _destination_to_type(destination)
    style = (travel_style or "normal").strip().lower()
    if style not in ("budget", "standard"):
        style = "standard" if style == "normal" else "standard"
    return estimate_trip_cost_breakdown(
        days=num_days,
        travelers=num_travelers,
        destination_type=dest_type,
        travel_style=style,
    )
