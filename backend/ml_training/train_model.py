"""
Train XGBoost hotel price model from CSV.
Saves model.pkl and encoders to app/ml/artifacts/ for the API to load.
Run from repo root: python -m ml_training.train_model
Or from backend: python -m ml_training.train_model (with data path adjusted).
"""
import os
import sys
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBRegressor

# Resolve paths: run from backend or project root
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BACKEND, "data", "travel_forecast_data.csv")
ARTIFACTS_DIR = os.path.join(BACKEND, "app", "ml", "artifacts")

FEATURES = [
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


def main():
    if not os.path.exists(DATA_PATH):
        print(f"Data not found: {DATA_PATH}")
        sys.exit(1)

    df = pd.read_csv(DATA_PATH)
    df["location"] = df["location"].str.strip().str.lower()
    df["season"] = df["season"].str.strip().str.lower()

    location_encoder = LabelEncoder()
    season_encoder = LabelEncoder()
    df["location"] = location_encoder.fit_transform(df["location"])
    df["season"] = season_encoder.fit_transform(df["season"])

    X = df[FEATURES]
    y = df["hotel_price"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=True, random_state=42)

    model = XGBRegressor(n_estimators=250, learning_rate=0.08, max_depth=6, random_state=42)
    model.fit(X_train, y_train)

    os.makedirs(ARTIFACTS_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(ARTIFACTS_DIR, "model.pkl"))
    joblib.dump(location_encoder, os.path.join(ARTIFACTS_DIR, "location_encoder.pkl"))
    joblib.dump(season_encoder, os.path.join(ARTIFACTS_DIR, "season_encoder.pkl"))

    score = model.score(X_test, y_test)
    print("Training complete. Models saved to app/ml/artifacts/")
    print(f"Test R² score: {score:.4f}")


if __name__ == "__main__":
    main()
