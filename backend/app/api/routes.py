from fastapi import APIRouter

from app.api.auth import router as auth_router
from app.api.weather import router as weather_router
from app.api.ml import router as ml_router
from app.api.hotels import router as hotels_router
from app.api.itinerary import router as itinerary_router
from app.api.feasibility import router as feasibility_router
from app.api.smart_itinerary import router as smart_itinerary_router
from app.api.booking_routes import router as booking_router
from app.api.bookings import router as bookings_router
from app.api.payment_routes import router as payment_router
from app.api.flights import router as flights_router
from app.api.profile import router as profile_router
from app.api.trains import router as trains_router
from app.api.buses import router as buses_router
from app.api.trips import router as trips_router
from app.api.google_places import router as google_places_router
from app.api.transport import router as transport_router
from app.api.nearby_services import router as nearby_services_router
from app.api.route import router as route_router
from app.api.chatbot import router as chatbot_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(weather_router)
api_router.include_router(ml_router)
api_router.include_router(hotels_router)
api_router.include_router(itinerary_router)
api_router.include_router(feasibility_router)
api_router.include_router(smart_itinerary_router)
api_router.include_router(booking_router)
api_router.include_router(bookings_router)
api_router.include_router(payment_router)
api_router.include_router(flights_router)
api_router.include_router(profile_router)
api_router.include_router(trains_router)
api_router.include_router(buses_router)
api_router.include_router(trips_router)
api_router.include_router(google_places_router)
api_router.include_router(transport_router)
api_router.include_router(nearby_services_router)
api_router.include_router(route_router)
api_router.include_router(chatbot_router)
