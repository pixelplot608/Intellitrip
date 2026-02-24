"""
Smart itinerary API: generate, regenerate-slot, regenerate-day, alternatives.
"""
from fastapi import APIRouter, HTTPException
from app.schemas.smart_itinerary import (
    SmartItineraryGenerateRequest,
    SmartItineraryRegenerateSlotRequest,
    SmartItineraryRegenerateDayRequest,
    SmartAlternativesRequest,
)
from app.services.smart_planner.planner_engine import generate_smart_itinerary
from app.services.smart_planner.regeneration import refill_slot, regenerate_day
from app.services.smart_planner.planner_engine import generate_smart_day_plan
from app.services.smart_planner.alternatives import get_alternatives_for_slot

router = APIRouter(prefix="/smart-itinerary", tags=["smart-itinerary"])


@router.post("/generate")
def post_smart_generate(body: SmartItineraryGenerateRequest):
    """Generate full multi-day smart itinerary. Returns list of day plans."""
    days = generate_smart_itinerary(
        destination=body.destination,
        start_date=body.start_date,
        end_date=body.end_date,
        interests=body.interests or None,
        travel_style=body.travel_style,
        user_profile=body.user_profile,
    )
    if not days:
        raise HTTPException(status_code=400, detail="Invalid dates or destination not supported")
    return {"success": True, "days": days, "destination": body.destination}


@router.post("/regenerate-slot")
def post_regenerate_slot(body: SmartItineraryRegenerateSlotRequest):
    """MODE A: Refill only one slot; keep rest intact; re-time downstream."""
    updated = refill_slot(
        day_plan=body.day_plan,
        slot_index=body.slot_index,
        destination=body.destination,
        interests=body.interests,
        new_activity=body.new_activity,
    )
    return {"success": True, "day_plan": updated}


@router.post("/regenerate-day")
def post_regenerate_day(body: SmartItineraryRegenerateDayRequest):
    """MODE B: Rebuild full day; preserve locked activities."""
    def build_fn(dest: str, day_num: int, date_str: str, ints: list | None, city: str):
        return generate_smart_day_plan(
            destination=dest,
            day_number=day_num,
            date=date_str,
            interests=ints,
            city=city,
        )
    updated = regenerate_day(
        day_plan=body.day_plan,
        destination=body.destination,
        interests=body.interests,
        locked_activity_ids=body.locked_activity_ids,
        build_fn=build_fn,
    )
    return {"success": True, "day_plan": updated}


@router.post("/alternatives")
def post_alternatives(body: SmartAlternativesRequest):
    """Get alternative suggestions for a time slot (nearby, interest-matched, time-fit)."""
    alts = get_alternatives_for_slot(
        destination=body.destination,
        slot_start_time=body.slot_start_time,
        slot_duration_minutes=body.slot_duration_minutes,
        current_activity_title=body.current_activity_title,
        interests=body.interests,
        existing_titles=body.existing_titles,
        max_suggestions=5,
    )
    return {"success": True, "alternatives": alts}
