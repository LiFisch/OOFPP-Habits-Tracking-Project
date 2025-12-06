"""
5 habits and about 4 weeks (28 days) of completion data
"""

import os
import sqlite3
from datetime import date, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "predefined_test.db")

# Deterministic IDs (so tests can rely on them)
HABITS = [
    # id,              name,             period, created_on
    ("H1DAILYWORKOUT", "Workout",        "daily",  "2025-10-01"),
    ("H2DAILYREAD",    "Read",           "daily",  "2025-10-01"),
    ("H3DAILYMEDIT",   "Meditate",       "daily",  "2025-10-01"),
    ("H4WEEKLYCLEAN",  "Clean apartment","weekly", "2025-09-15"),
    ("H5WEEKLYCALL",   "Call family",    "weekly", "2025-09-15"),
]

def create_tables(db: sqlite3.Connection) -> None:
    db.execute("PRAGMA foreign_keys = ON;")
    cur = db.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS habits (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            period TEXT NOT NULL,
            created_on TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS completions (
            habit_id TEXT NOT NULL,
            date TEXT NOT NULL,
            UNIQUE (habit_id, date),
            FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE
        );
    """)
    db.commit()

def seed_habits(db: sqlite3.Connection) -> None:
    cur = db.cursor()
    for h in HABITS:
        cur.execute("INSERT OR REPLACE INTO habits(id, name, period, created_on) VALUES (?,?,?,?)", h)
    db.commit()

def iso_days_back(n: int):
    """Return list of ISO date strings for the last n days (including today), ascending."""
    today = date.today()
    days = [today - timedelta(days=i) for i in range(n-1, -1, -1)]
    return [d.isoformat() for d in days]

def seed_completions(db: sqlite3.Connection) -> None:
    cur = db.cursor()

    # Generate a 28-day window (= 4 weeks), with today included.
    window = iso_days_back(28)

    # Workout (daily): almost perfect streak, with one intentional break in the middle.
    for d in window:
        if d.endswith("-08"):  # break once intentionally
            continue
        cur.execute("INSERT OR IGNORE INTO completions(habit_id, date) VALUES (?,?)",
                    ("H1DAILYWORKOUT", d))

    # Read (daily): completed every second day
    for i, d in enumerate(window):
        if i % 2 == 0:
            cur.execute("INSERT OR IGNORE INTO completions(habit_id, date) VALUES (?,?)",
                        ("H2DAILYREAD", d))

    # Meditate (daily): completed only on some days to simulate an irregular habit.
    for i, d in enumerate(window):
        if i % 3 == 0:
            cur.execute("INSERT OR IGNORE INTO completions(habit_id, date) VALUES (?,?)",
                        ("H3DAILYMEDIT", d))

    # Clean apartment (weekly): completed on four Mondays within the 4-week window.
    for d in window:
        y, m, dd = map(int, d.split("-"))
        if date(y, m, dd).weekday() == 0:  # Monday
            cur.execute("INSERT OR IGNORE INTO completions(habit_id, date) VALUES (?,?)",
                        ("H4WEEKLYCLEAN", d))

    # Call family (weekly): completed on three out of four Sundays to simulate a broken streak.
    sundays = []
    for d in window:
        y, m, dd = map(int, d.split("-"))
        if date(y, m, dd).weekday() == 6:  # Sunday
            sundays.append(d)
    sundays.sort()
    for i, d in enumerate(sundays):
        if i == 1:  # skip the second Sunday to create a break
            continue
        cur.execute("INSERT OR IGNORE INTO completions(habit_id, date) VALUES (?,?)",
                    ("H5WEEKLYCALL", d))

    db.commit()

def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    db = sqlite3.connect(DB_PATH)
    try:
        create_tables(db)
        seed_habits(db)
        seed_completions(db)
        print(f"Seeded {DB_PATH}")
    finally:
        db.close()

if __name__ == "__main__":
    main()


