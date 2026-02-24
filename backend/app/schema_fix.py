"""
Safe auto-schema sync for SQLite: add missing columns to trips table.
Run once at app startup. Does not delete or drop any data.
SQLite only; no-op for other dialects.
"""
from sqlalchemy import text


# Columns that must exist on trips (SQLite stores JSON as TEXT)
TRIPS_COLUMNS = (
    "trip_inputs",
    "itinerary_full",
    "flights",
    "hotels",
    "trains",
    "buses",
    "metro",
    "expenses",
)


def run_schema_fix(engine):
    """
    If using SQLite: ensure table 'trips' has required columns; add any missing as TEXT.
    Safe to call every startup. Does not delete user data.
    """
    if engine is None:
        return
    drivername = (engine.url.drivername or "").lower()
    if "sqlite" not in drivername:
        return

    with engine.connect() as conn:
        # Check if table trips exists
        if engine.dialect.name == "sqlite":
            r = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='trips'"))
            if r.scalar() is None:
                conn.commit()
                return
        else:
            return

        # Get existing columns
        r = conn.execute(text("PRAGMA table_info(trips)"))
        existing = {row[1] for row in r.fetchall()}

        added = 0
        for col in TRIPS_COLUMNS:
            if col not in existing:
                conn.execute(text(f"ALTER TABLE trips ADD COLUMN {col} TEXT"))
                added += 1
        conn.commit()
        if added:
            print("Trips table schema auto-updated (missing columns added safely)")
