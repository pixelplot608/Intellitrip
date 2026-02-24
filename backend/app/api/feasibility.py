"""
Standalone feasibility check endpoint.
Returns estimated_minimum_cost, status, and smart recovery options without generating itinerary.
"""
from fastapi import APIRouter, Depends
from app.schemas.itinerary import (
    CheckFeasibilityRequest,
    CheckFeasibilityResponse,
    CostBreakdown,
)
from app.services.feasibility_engine import (
    estimate_trip_cost_breakdown,
    check_feasibility,
    build_ui_changes,
    get_suggestions,
)
from app.models.user import User
from app.auth_core.security import get_current_user

router = APIRouter(tags=["feasibility"])


def _destination_to_type(destination: str) -> str:
    d = (destination or "").strip().lower()
    if d in ("bangalore", "chennai", "delhi", "hyderabad"):
        return "intercity"
    return "intercity"


@router.post("/check-feasibility", response_model=CheckFeasibilityResponse)
def post_check_feasibility(
    body: CheckFeasibilityRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Check if a trip is feasible given budget and constraints.
    Returns estimated_minimum_cost, status (feasible | tight | not_practical),
    cost_breakdown, and smart recovery options. Never rejects the user — always
    provides a path forward.
    """
    dest_type = _destination_to_type(body.destination)
    style = "budget" if body.travel_style == "budget" else "standard"
    if body.travel_style == "premium":
        style = "standard"
    cost_breakdown = estimate_trip_cost_breakdown(
        days=body.num_days,
        travelers=body.num_travelers,
        destination_type=dest_type,
        travel_style=style,
        user_profile=body.user_profile,
    )
    total = cost_breakdown.get("total", cost_breakdown.get("total_estimated", 0))
    status = check_feasibility(body.total_budget, total)
    breakdown = CostBreakdown(
        transport=cost_breakdown.get("transport", 0),
        stay=cost_breakdown.get("stay", 0),
        food=cost_breakdown.get("food", 0),
        local=cost_breakdown.get("local", 0),
        total=total,
        total_estimated=total,
    )
    if status == "not_practical":
        sugg = get_suggestions(
            body.total_budget,
            total,
            body.num_days,
            body.num_travelers,
            body.destination,
            body.user_profile,
        )
        ui = build_ui_changes(
            body.total_budget,
            cost_breakdown,
            "not_practical",
            body.num_days,
            body.num_travelers,
            body.destination,
            body.travel_style,
            suggestions=sugg,
            user_profile=body.user_profile,
        )
        return CheckFeasibilityResponse(
            status="not_practical",
            estimated_minimum_cost=total,
            cost_breakdown=breakdown,
            message_for_user=ui.get("message_for_user", ""),
            suggested_budget=ui.get("suggested_budget"),
            adjusted_days=ui.get("adjusted_days"),
            adjusted_travelers=ui.get("adjusted_travelers"),
            alternative_destination=ui.get("alternative_destination"),
            alternative_destination_key=ui.get("alternative_destination_key"),
            suggestions=ui.get("suggestions"),
            show_itinerary=False,
        )
    if status == "tight":
        ui = build_ui_changes(
            body.total_budget,
            cost_breakdown,
            "tight",
            body.num_days,
            body.num_travelers,
            body.destination,
            body.travel_style,
        )
        return CheckFeasibilityResponse(
            status="tight",
            estimated_minimum_cost=total,
            cost_breakdown=breakdown,
            message_for_user=ui.get("message_for_user", ""),
            show_itinerary=True,
        )
    ui = build_ui_changes(
        body.total_budget,
        cost_breakdown,
        "feasible",
        body.num_days,
        body.num_travelers,
        body.destination,
        body.travel_style,
    )
    return CheckFeasibilityResponse(
        status="feasible",
        estimated_minimum_cost=total,
        cost_breakdown=breakdown,
        message_for_user=ui.get("message_for_user", ""),
        show_itinerary=True,
    )
