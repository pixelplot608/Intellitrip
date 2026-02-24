"""
Transport comparison engine (simulation). No paid API.
Lists bus/train/flight options, highlights cheapest, price table, redirect-only booking link.
"""
from __future__ import annotations
import hashlib


# Simulated base prices (INR) and durations by type; vary by route hash for consistency
def _simulate_options(origin: str, destination: str, travel_date: str) -> list[dict]:
    key = f"{origin}|{destination}|{travel_date}"
    seed = int(hashlib.md5(key.encode()).hexdigest()[:8], 16)
    r = (seed % 1000) / 1000.0

    options = [
        {
            "type": "bus",
            "provider": "Simulated Bus Co",
            "price_inr": int(800 + r * 400),
            "duration_hours": round(6 + r * 4, 1),
            "booking_redirect_url": "https://example.com/book/bus?redirect=1",
        },
        {
            "type": "train",
            "provider": "Simulated Rail",
            "price_inr": int(600 + r * 500),
            "duration_hours": round(4 + r * 3, 1),
            "booking_redirect_url": "https://example.com/book/train?redirect=1",
        },
        {
            "type": "flight",
            "provider": "Simulated Airways",
            "price_inr": int(3500 + r * 2000),
            "duration_hours": round(1.2 + r * 0.6, 1),
            "booking_redirect_url": "https://example.com/book/flight?redirect=1",
        },
    ]
    return options


def get_transport_comparison(
    origin: str,
    destination: str,
    travel_date: str,
) -> dict:
    """
    Return multiple transport options (bus/train/flight), cheapest highlighted,
    price comparison table, redirect-only booking link, and best-choice explanation.
    Simulated data only; no paid API.
    """
    origin = (origin or "Your City").strip()
    destination = (destination or "").strip()
    travel_date = str(travel_date).strip() or "2025-01-01"

    options = _simulate_options(origin, destination, travel_date)
    for o in options:
        o["is_cheapest"] = False

    cheapest = min(options, key=lambda x: x["price_inr"])
    cheapest["is_cheapest"] = True

    # Price comparison table (rows for API/UI)
    price_table = [
        {"mode": o["type"].upper(), "provider": o["provider"], "price_inr": o["price_inr"], "duration_hours": o["duration_hours"], "is_cheapest": o["is_cheapest"]}
        for o in options
    ]

    best_choice_explanation = (
        f"Best value: {cheapest['type'].upper()} ({cheapest['provider']}) at ₹{cheapest['price_inr']} "
        f"({cheapest['duration_hours']}h). "
    )
    if cheapest["type"] == "bus":
        best_choice_explanation += "Bus is cheapest; choose train or flight if you prefer speed."
    elif cheapest["type"] == "train":
        best_choice_explanation += "Train offers a good balance of cost and time."
    else:
        best_choice_explanation += "Flight is fastest; bus or train are cheaper alternatives."

    return {
        "origin": origin,
        "destination": destination,
        "travel_date": travel_date,
        "options": options,
        "price_comparison_table": price_table,
        "cheapest_option": cheapest,
        "best_choice_explanation": best_choice_explanation,
        "booking_note": "Use the booking_redirect_url for each option to complete booking externally.",
    }
