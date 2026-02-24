"""
Build feature vector and run hotel price prediction.
Uses model and encoders from model_loader.
"""
import numpy as np
from app.ml.model_loader import get_model, get_location_encoder, get_season_encoder

# Month -> season (must match training data: winter, summer, monsoon, peak, autumn)
SEASON_MAP = {
    1: "winter",
    2: "winter",
    3: "summer",
    4: "summer",
    5: "peak",
    6: "monsoon",
    7: "monsoon",
    8: "monsoon",
    9: "monsoon",
    10: "autumn",
    11: "autumn",
    12: "winter",
}

FEATURE_ORDER = [
    "location",
    "flight_price",
    "bus_price",
    "train_price",
    "season",
    "holiday",
    "crowd_index",
    "temperature",
    "is_weekend",
    "month",
    "year",
]


def predict_hotel_price(
    place: str,
    month: int = 1,
    year: int = 2025,
    temperature: float | None = None,
    flight_price: float = 3500,
    bus_price: float = 900,
    train_price: float = 700,
    holiday: int = 0,
    crowd_index: float = 0.4,
    is_weekend: int = 0,
) -> dict:
    """
    Return { "place", "estimated_hotel_price", "month", "year" } or { "error": "..." }.
    """
    place = place.strip().lower()
    month = max(1, min(12, month))
    year = max(2020, min(2030, year))
    if temperature is None:
        temperature = 28.0
    season = SEASON_MAP.get(month, "summer")

    try:
        loc_enc = get_location_encoder()
        season_enc = get_season_encoder()
    except FileNotFoundError as e:
        return {"error": str(e), "place": place, "estimated_hotel_price": 0.0, "month": month, "year": year}

    # Encode location: must be seen during training
    try:
        loc_val = loc_enc.transform([place])[0]
    except ValueError:
        known = list(loc_enc.classes_)
        return {
            "error": f"Location '{place}' not in training set. Supported: {known}",
            "place": place,
            "estimated_hotel_price": 0.0,
            "month": month,
            "year": year,
        }

    try:
        season_val = season_enc.transform([season])[0]
    except ValueError:
        season_val = 0

    X = np.array([[
        loc_val,
        flight_price,
        bus_price,
        train_price,
        season_val,
        holiday,
        crowd_index,
        temperature,
        is_weekend,
        month,
        year,
    ]])

    model = get_model()
    price = float(model.predict(X)[0])
    return {
        "place": place.title(),
        "estimated_hotel_price": round(price, 2),
        "month": month,
        "year": year,
    }
