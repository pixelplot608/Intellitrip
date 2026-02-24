from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.schemas.trip import TripCreate, TripResponse, ItineraryResponse, ItineraryDay
from app.schemas.weather import WeatherResponse, WeatherQuery
from app.schemas.ml import HotelPricePredictionResponse, HotelPricePredictionQuery

__all__ = [
    "UserCreate", "UserLogin", "UserResponse", "Token",
    "TripCreate", "TripResponse", "ItineraryResponse", "ItineraryDay",
    "WeatherResponse", "WeatherQuery",
    "HotelPricePredictionResponse", "HotelPricePredictionQuery",
]
