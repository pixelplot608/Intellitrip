"""
Lazy-load XGBoost model and encoders from app/ml/artifacts/.
"""
import os
import joblib

_BASE = os.path.join(os.path.dirname(__file__), "artifacts")
_model = None
_location_encoder = None
_season_encoder = None


def _path(name: str) -> str:
    return os.path.join(_BASE, name)


def get_model():
    global _model
    if _model is None:
        p = _path("model.pkl")
        if not os.path.exists(p):
            raise FileNotFoundError("Model not found. Run: python -m ml_training.train_model")
        _model = joblib.load(p)
    return _model


def get_location_encoder():
    global _location_encoder
    if _location_encoder is None:
        p = _path("location_encoder.pkl")
        if not os.path.exists(p):
            raise FileNotFoundError("Location encoder not found. Run: python -m ml_training.train_model")
        _location_encoder = joblib.load(p)
    return _location_encoder


def get_season_encoder():
    global _season_encoder
    if _season_encoder is None:
        p = _path("season_encoder.pkl")
        if not os.path.exists(p):
            raise FileNotFoundError("Season encoder not found. Run: python -m ml_training.train_model")
        _season_encoder = joblib.load(p)
    return _season_encoder


def is_ready() -> bool:
    return os.path.exists(_path("model.pkl")) and os.path.exists(_path("location_encoder.pkl")) and os.path.exists(_path("season_encoder.pkl"))
