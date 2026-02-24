from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from app.database import Base


class BookingRecommendation(Base):
    __tablename__ = "booking_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=True)
    location = Column(String(255), nullable=False)
    best_month = Column(Integer, nullable=False)
    best_year = Column(Integer, nullable=False)
    estimated_price = Column(Float, nullable=False)
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
