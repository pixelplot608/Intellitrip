from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class HotelPrediction(Base):
    __tablename__ = "hotel_predictions"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=True)
    location = Column(String(255), nullable=False)
    month = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    predicted_price = Column(Float, nullable=False)
    features_used = Column(String(500), nullable=True)  # optional snapshot
    created_at = Column(DateTime(timezone=True), server_default=func.now())
