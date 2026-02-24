"""
ML endpoints: hotel price prediction.
"""
from fastapi import APIRouter, Query
from app.schemas.ml import HotelPricePredictionResponse
from app.ml.predict import predict_hotel_price

router = APIRouter(tags=["ml"])


@router.get("/predict-hotel-price", response_model=HotelPricePredictionResponse)
def get_predict_hotel_price(
    place: str = Query(..., description="Destination (e.g. goa, bangalore, chennai)"),
    month: int = Query(1, ge=1, le=12),
    year: int = Query(2025, ge=2020, le=2030),
    temperature: float | None = Query(None),
):
    """Predict hotel price for a destination and month using XGBoost model."""
    result = predict_hotel_price(place=place, month=month, year=year, temperature=temperature)
    if "error" in result:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=result["error"])
    return result
