"""
Travel data simulation engine: flights, trains, buses, hotels.
No external APIs. In-memory availability; decreases on booking.
"""
from app.services.travel_simulation.availability import (
    get_availability,
    reduce_availability,
    ensure_availability,
)
from app.services.travel_simulation.flights_engine import search_flights_sim
from app.services.travel_simulation.trains_engine import search_trains_sim
from app.services.travel_simulation.buses_engine import search_buses_sim
from app.services.travel_simulation.hotels_engine import search_hotels_sim

__all__ = [
    "get_availability",
    "reduce_availability",
    "ensure_availability",
    "search_flights_sim",
    "search_trains_sim",
    "search_buses_sim",
    "search_hotels_sim",
]
