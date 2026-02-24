from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    destination = Column(String(255), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    budget = Column(Float, nullable=True)
    interests = Column(JSON, nullable=True)  # e.g. ["beach", "culture", "food"]
    status = Column(String(50), default="draft")  # draft, confirmed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Full trip payload (extended; nullable for backward compat)
    trip_inputs = Column(JSON, nullable=True)   # destination, dates, travelers, preferences, budget, etc.
    itinerary_full = Column(JSON, nullable=True)  # full multi-day plan with activities, locked state
    flights = Column(JSON, nullable=True)        # list of confirmed flight booking data
    hotels = Column(JSON, nullable=True)        # list of confirmed hotel booking data
    trains = Column(JSON, nullable=True)        # list of confirmed train booking data
    buses = Column(JSON, nullable=True)         # list of confirmed bus booking data
    metro = Column(JSON, nullable=True)         # list of metro/public transport entries
    expenses = Column(JSON, nullable=True)      # optional expense items

    user = relationship("User", back_populates="trips")
    itineraries = relationship("Itinerary", back_populates="trip", cascade="all, delete-orphan")


class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False)
    day_number = Column(Integer, nullable=False)
    date = Column(Date, nullable=False)
    activities = Column(JSON, nullable=False)  # list of {time_slot, activity, location, notes}
    weather_forecast = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trip = relationship("Trip", back_populates="itineraries")
