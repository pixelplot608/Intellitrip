"""
AI Itinerary Generator: day-wise, time-slotted plans with optional weather and hotel price.
Includes Feasibility Engine (India cost model) and ui_changes for frontend sync.
"""
from datetime import date, timedelta
from copy import deepcopy
import random
from app.services.itinerary_data import get_destination_data, get_coordinates
from app.services.weather_service import get_weather
from app.services.dynamic_scheduler import adjust_itinerary_for_weather, _compute_risk_and_changes
from app.services.feasibility_engine import (
    estimate_trip_cost,
    estimate_trip_cost_breakdown,
    estimate_minimum_cost,
    check_feasibility,
    build_ui_changes,
    get_savings_tips,
    get_suggestions,
    NOT_PRACTICAL_MESSAGE,
    NOT_PRACTICAL_SUGGESTIONS,
)
from app.ml.predict import predict_hotel_price
from app.services.crowd_predictor import get_crowd_for_date
from app.services.traffic_optimizer import get_traffic_optimization
from app.services.transport_comparison import get_transport_comparison
from app.services.live_monitoring import run_live_monitoring
from app.services.smart_simulation import run_smart_simulation
from app.services.explainable_activity import enrich_activity


def _build_activities_for_day(
    dest_data: dict,
    day_index: int,
    interests: list[str] | None,
) -> list[dict]:
    """Build activity list for one day from slots; uses real attractions and restaurants when available."""
    activities = []
    slots = dest_data.get("default_slots", [])
    top_places = dest_data.get("top_places", [])
    attractions = dest_data.get("real_attractions", [])
    restaurants = dest_data.get("real_restaurants", [])

    used_attraction_indices: set[int] = set()

    for i, slot in enumerate(slots):
        suggestions = slot.get("suggestions", ["Sightseeing"])
        slot_type = (slot.get("type") or "outdoor").lower()
        suggestion = (suggestions[0] if suggestions else "Sightseeing").strip()

        is_meal = slot_type == "break" or "lunch" in suggestion.lower() or "dinner" in suggestion.lower() or "breakfast" in suggestion.lower()

        if is_meal and restaurants:
            meal = "lunch"
            if "dinner" in suggestion.lower():
                meal = "dinner"
            elif "breakfast" in suggestion.lower():
                meal = "breakfast"
            candidates = [r for r in restaurants if (r.get("meal") or "").lower() == meal]
            if not candidates:
                candidates = list(restaurants)
            rest = random.choice(candidates)
            activity_name = f"{meal.capitalize()} — {rest.get('name', '')}, {rest.get('area', '')}"
            location = rest.get("area", "")
        elif attractions:
            available = [j for j in range(len(attractions)) if j not in used_attraction_indices]
            if not available:
                available = list(range(len(attractions)))
            idx = random.choice(available)
            used_attraction_indices.add(idx)
            att = attractions[idx]
            activity_name = att.get("name", suggestion)
            location = att.get("area", dest_data.get("about", ""))
        else:
            place_idx = (day_index + i) % len(top_places) if top_places else 0
            activity_name = suggestions[0] if suggestions else "Sightseeing"
            if top_places:
                activity_name = f"{activity_name} — {top_places[place_idx]}"
            location = top_places[place_idx] if top_places else dest_data.get("about", "")

        activities.append({
            "time_slot": slot.get("time_slot", ""),
            "activity": activity_name,
            "location": location,
            "notes": slot.get("type", ""),
        })
    return activities


def generate_itinerary(
    destination: str,
    start_date: date,
    end_date: date,
    budget: float | None = None,
    interests: list[str] | None = None,
    num_travelers: int = 1,
    travel_style: str = "normal",
    include_weather: bool = True,
    include_hotel_prediction: bool = True,
    simulation_mode: bool = False,
    user_profile: dict | None = None,
) -> dict:
    """
    Generate day-wise itinerary. Returns:
    {
      destination, start_date, end_date,
      estimated_hotel_price?: float,
      days: [ { day_number, date, activities: [...], weather_forecast?: {...} } ]
    }
    """
    dest = destination.strip().lower()
    dest_data = get_destination_data(destination)
    if not dest_data:
        return {
            "error": f"Destination '{destination}' not supported. Try: goa, kerala, karnataka, bangalore, chennai, delhi, hyderabad, munnar",
            "destination": destination,
            "days": [],
        }

    if end_date < start_date:
        end_date = start_date

    days_count = (end_date - start_date).days + 1
    days_list = []
    weather_by_day = None

    # ----- FEASIBILITY GUARD (mandatory): Budget validation FIRST. Do NOT call planner if not_practical. -----
    budget_val = budget if budget is not None else 0.0
    trip_type = "intercity"
    if user_profile:
        traits = user_profile.get("derived_traits") or {}
        style_from_profile = (traits.get("budget_sensitivity") or "").lower()
        if style_from_profile == "high":
            travel_style_eff = "budget"
        elif style_from_profile == "low":
            travel_style_eff = "premium"
        else:
            travel_style_eff = travel_style or "normal"
        from app.services.feasibility_engine import _destination_to_type
        dest_type = _destination_to_type(destination)
        style = "budget" if travel_style_eff == "budget" else "standard"
        if travel_style_eff == "premium":
            style = "standard"
        cost_breakdown_result = estimate_trip_cost_breakdown(
            days=days_count,
            travelers=num_travelers,
            destination_type=dest_type,
            travel_style=style,
            user_profile=user_profile,
        )
        estimated_total = cost_breakdown_result.get("total", cost_breakdown_result.get("total_estimated", 0))
        breakdown = {
            "transport": cost_breakdown_result.get("transport", 0),
            "stay": cost_breakdown_result.get("stay", 0),
            "food": cost_breakdown_result.get("food", 0),
            "local": cost_breakdown_result.get("local", 0),
        }
    else:
        estimated = estimate_trip_cost(days=days_count, travelers=num_travelers, trip_type=trip_type)
        estimated_total = estimated["total_cost"]
        breakdown = estimated["breakdown"]

    cost_breakdown = {
        "transport": breakdown.get("transport", 0),
        "stay": breakdown.get("stay", 0),
        "food": breakdown.get("food", 0),
        "local": breakdown.get("local", 0),
        "total": estimated_total,
        "total_estimated": estimated_total,
    }

    if budget_val < 0.7 * estimated_total:
        # RETURN IMMEDIATELY — do not call AI / planner. Use get_suggestions for recovery options.
        sugg = get_suggestions(
            budget_val, estimated_total, days_count, num_travelers, destination, user_profile
        )
        ui_changes = {
            "budget_status": "not_practical",
            "estimated_cost": estimated_total,
            "suggested_budget": sugg.get("minimum_budget"),
            "adjusted_days": sugg.get("suggested_days"),
            "adjusted_travelers": sugg.get("suggested_travelers"),
            "alternative_destination": sugg.get("alternative_destination"),
            "alternative_destination_key": sugg.get("alternative_destination_key"),
            "show_itinerary": False,
            "cost_breakdown": {
                "transport": breakdown["transport"],
                "stay": breakdown["stay"],
                "food": breakdown["food"],
                "local": breakdown["local"],
                "total": estimated_total,
            },
            "warning_message": NOT_PRACTICAL_MESSAGE,
            "message_for_user": NOT_PRACTICAL_MESSAGE,
            "suggestions": sugg.get("tips"),
        }
        return {
            "status": "not_practical",
            "message": NOT_PRACTICAL_MESSAGE,
            "estimated_cost": estimated_total,
            "suggestions": NOT_PRACTICAL_SUGGESTIONS,
            "destination": destination.strip().title(),
            "description": dest_data.get("about", ""),
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": [],
            "budget": budget_val,
            "interests": interests,
            "ui_changes": ui_changes,
            "savings_tips": None,
        }

    budget_status = "feasible" if budget_val >= estimated_total else "tight"
    ui_changes = build_ui_changes(
        budget=budget_val,
        cost_breakdown=cost_breakdown,
        budget_status=budget_status,
        num_days=days_count,
        num_travelers=num_travelers,
        destination=destination,
        travel_style=travel_style or "normal",
        suggestions=None,
        user_profile=user_profile,
    )

    # ----- Feasible or tight: proceed with itinerary generation -----
    if include_weather:
        coords = get_coordinates(destination)
        if coords:
            lat, lon = coords
            weather_data = get_weather(lat, lon, days=min(days_count, 16))
            if weather_data.get("success") and weather_data.get("daily"):
                weather_by_day = weather_data["daily"]

    for d in range(days_count):
        day_date = start_date + timedelta(days=d)
        activities = _build_activities_for_day(dest_data, d, interests)
        day_obj = {
            "day_number": d + 1,
            "date": day_date.isoformat(),
            "activities": activities,
            "weather_forecast": None,
            "notes": None,
        }
        if weather_by_day:
            times = weather_by_day.get("time", [])
            if d < len(times):
                day_obj["weather_forecast"] = {
                    "date": times[d],
                    "temperature_2m_max": weather_by_day.get("temperature_2m_max", [None])[d] if d < len(weather_by_day.get("temperature_2m_max", [])) else None,
                    "temperature_2m_min": weather_by_day.get("temperature_2m_min", [None])[d] if d < len(weather_by_day.get("temperature_2m_min", [])) else None,
                    "precipitation_sum": weather_by_day.get("precipitation_sum", [None])[d] if d < len(weather_by_day.get("precipitation_sum", [])) else None,
                    "weathercode": weather_by_day.get("weathercode", [None])[d] if d < len(weather_by_day.get("weathercode", [])) else None,
                }
        days_list.append(day_obj)

    original_plan = deepcopy(days_list)
    optimized_plan = adjust_itinerary_for_weather(days_list)
    changes, risk_score, explanation, structured_changes = _compute_risk_and_changes(
        original_plan, optimized_plan, weather_by_day
    )

    traffic_explanation = None
    traffic_confidence = None
    for day in optimized_plan:
        acts = day.get("activities") or []
        if len(acts) > 1:
            opt = get_traffic_optimization(acts)
            day["activities"] = opt["reordered_activities"]
            if traffic_explanation is None:
                traffic_explanation = opt["explanation"]
                traffic_confidence = opt["confidence"]

    # When tight, add note that plan is optimized for budget
    explanation_final = explanation
    if budget_status == "tight":
        explanation_final = (explanation or "") + " This plan is optimized for your budget."

    result = {
        "status": budget_status,
        "message": ui_changes.get("warning_message") or ui_changes.get("message_for_user", ""),
        "estimated_cost": estimated_total,
        "suggestions": None,
        "destination": destination.strip().title(),
        "description": dest_data.get("about", ""),
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "days": optimized_plan,
        "original_plan": original_plan,
        "optimized_plan": optimized_plan,
        "changes": changes,
        "changes_structured": structured_changes,
        "risk_score": risk_score,
        "explanation": explanation_final,
        "ui_changes": ui_changes,
        "savings_tips": get_savings_tips(travel_style or "normal", budget_status)
        if budget_status in ("feasible", "tight")
        else None,
    }
    if budget is not None:
        result["budget"] = budget
    if interests:
        result["interests"] = interests

    if include_hotel_prediction:
        try:
            pred = predict_hotel_price(dest, start_date.month, start_date.year)
            if "error" not in pred:
                result["estimated_hotel_price"] = pred.get("estimated_hotel_price")
        except Exception:
            pass

    try:
        result["crowd"] = get_crowd_for_date(start_date)
    except Exception:
        pass

    if traffic_explanation is not None:
        result["traffic_optimization"] = {
            "explanation": traffic_explanation,
            "confidence": traffic_confidence,
        }

    if simulation_mode:
        try:
            traffic_hours_sim = []
            for day in optimized_plan:
                for act in day.get("activities") or []:
                    slot = (act or {}).get("time_slot", "")
                    if slot and "-" in slot:
                        part = slot.strip().split("-")[0].strip()
                        if len(part) >= 2 and part[:2].isdigit():
                            traffic_hours_sim.append(int(part[:2]))
            sim_result = run_smart_simulation(
                start_date=start_date,
                days_with_weather=optimized_plan,
                activity_start_hours=traffic_hours_sim,
                crowd_data=result.get("crowd"),
                num_days=days_count,
            )
            result["simulation"] = sim_result
        except Exception:
            pass

    try:
        transport = get_transport_comparison(
            origin="Your City",
            destination=result["destination"],
            travel_date=start_date.isoformat(),
        )
        result["transport_options"] = transport
    except Exception:
        pass

    try:
        crowd_curve = (result.get("crowd") or {}).get("hourly_curve") or []
        interests_list = result.get("interests") or []
        top_places_list = dest_data.get("top_places") or []
        for day in result.get("days") or []:
            day_forecast = day.get("weather_forecast") if isinstance(day, dict) else None
            for act in day.get("activities") or []:
                if not isinstance(act, dict):
                    continue
                extra = enrich_activity(
                    act,
                    weather_forecast=day_forecast,
                    crowd_hourly_curve=crowd_curve,
                    interests=interests_list,
                    top_places=top_places_list,
                )
                act.update(extra)
    except Exception:
        pass

    try:
        traffic_hours = []
        for day in optimized_plan:
            for act in day.get("activities") or []:
                slot = (act or {}).get("time_slot", "")
                if slot and "-" in slot:
                    part = slot.strip().split("-")[0].strip()
                    if len(part) >= 2 and part[:2].isdigit():
                        traffic_hours.append(int(part[:2]))
        crowd_list = []
        if result.get("crowd"):
            c = result["crowd"]
            curve = c.get("hourly_curve") or []
            crowd_list = [{"date": start_date.isoformat(), "crowd_score": max(curve, default=0)}]
        monitoring = run_live_monitoring(
            days_with_weather=optimized_plan,
            traffic_hours_used=traffic_hours,
            crowd_by_day=crowd_list,
        )
        result["live_monitoring"] = monitoring
    except Exception:
        pass

    return result
