from pydantic import BaseModel


class HotelItem(BaseModel):
    id: str
    name: str
    address: str | None
    latitude: float | None
    longitude: float | None
    city_code: str
    price: float | None = None


class HotelsResponse(BaseModel):
    success: bool
    hotels: list[HotelItem]
    error: str | None = None
