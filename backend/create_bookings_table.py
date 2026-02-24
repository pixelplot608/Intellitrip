"""
One-time script to create the bookings table. Run from backend: python create_bookings_table.py
Does not modify existing tables.
"""
from app.database import engine, Base
from app.models.booking import Booking

if __name__ == "__main__":
    Booking.__table__.create(engine, checkfirst=True)
    print("Bookings table created or already exists.")
