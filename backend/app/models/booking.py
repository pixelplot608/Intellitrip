"""
Bookings table — new table only. Do not modify existing tables.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    type = Column(String(50), nullable=False)  # hotel, flight, train, bus
    provider = Column(String(50), nullable=True)  # amadeus, railway, mock, etc.
    booking_ref = Column(String(255), nullable=True)
    payment_id = Column(String(255), nullable=True)
    details_json = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    status = Column(String(50), default="pending")  # pending, confirmed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
