from pydantic import BaseModel


class HotelPricePredictionQuery(BaseModel):
    place: str
    month: int = 1
    year: int = 2025
    temperature: float | None = None


class HotelPricePredictionResponse(BaseModel):
    place: str
    estimated_hotel_price: float
    month: int
    year: int
