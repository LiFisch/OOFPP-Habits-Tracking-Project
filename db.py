"""SQLite storage layer for habits and completions."""

import sqlite3

def get_db(path: str = "main.db") -> sqlite3.Connection:
    """Open a SQLite database connection and enable foreign key support.
    Args:
        path: Path to the SQLite database file.
    Returns:
        SQLite database connection.
    """
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def create_tables(db: sqlite3.Connection) -> None:
    """
    Create tables for habits and completions.
    """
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

from typing import List, Tuple, Optional
from datetime import date as _date

def add_habit(db, habit_id: str, name: str, period: str, created_on: str) -> None:
    """Insert a new habit row.
    Args:
        db: SQLite database connection.
        habit_id: Habit ID.
        name: Habit name.
        period: Habit period, daily or weekly.
        created_on: Habit creation date, YYYY-MM-DD.
    """
    cur = db.cursor()
    cur.execute("INSERT INTO habits(id, name, period, created_on) VALUES (?,?,?,?)",
                (habit_id, name, period, created_on))
    db.commit()

def get_habits(db) -> List[Tuple[str, str, str, str]]:
    """Return all habits sorted by name."""
    cur = db.cursor()
    cur.execute("SELECT id, name, period, created_on FROM habits ORDER BY name")
    return cur.fetchall()

def add_completion(db, habit_id: str, d: Optional[str] = None) -> None:
    """Insert a completion event for a habit on a given date.
    If the date is None, today's date is used. Duplicate (habit_id, date) pairs are ignored by the UNIQUE constraint.

    Args:
        db: SQLite database connection.
        habit_id: Habit ID.
        d: date YYYY-MM-DD or None.
    """
    if d is None:
        d = _date.today().isoformat()
    cur = db.cursor()
    cur.execute("INSERT OR IGNORE INTO completions(habit_id, date) VALUES (?,?)", (habit_id, d))
    db.commit()

def get_completions(db, habit_id: str) -> List[str]:
    """Return all completion events for a habit on a given date."""
    cur = db.cursor()
    cur.execute("SELECT date FROM completions WHERE habit_id=? ORDER BY date", (habit_id,))
    return [row[0] for row in cur.fetchall()]

def delete_habit(db, habit_id: str) -> None:
    """Delete a habit by id. Completions are removed via ON DELETE CASCADE."""
    cur = db.cursor()
    cur.execute("DELETE FROM habits WHERE id = ?", (habit_id,))
    db.commit()

