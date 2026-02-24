"""
One-time migration: add full-trip columns to existing trips table.
Run once if you have an existing database: python -m app.migrations.add_trip_columns
"""
import sqlite3
import os

def run():
    path = os.path.join(os.path.dirname(__file__), "..", "..", "app.db")
    if not os.path.isfile(path):
        return
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(trips)")
    cols = {row[1] for row in cur.fetchall()}
    for col in ("trip_inputs", "itinerary_full", "flights", "hotels", "trains", "buses"):
        if col not in cols:
            cur.execute(f"ALTER TABLE trips ADD COLUMN {col} TEXT")
    conn.commit()
    conn.close()

if __name__ == "__main__":
    run()
    print("Done.")
