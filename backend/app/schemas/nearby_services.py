from pydantic import BaseModel


class NearbyPlace(BaseModel):
    name: str | None
    lat: float
    lng: float
    type: str  # "hospital" | "clinic" | "police"
    address: str | None = None
    opening_hours: str | None = None


class NearbyServicesResponse(BaseModel):
    hospitals: list[NearbyPlace]
    clinics: list[NearbyPlace]
    police: list[NearbyPlace]
