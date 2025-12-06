"""Domain classes: TimeSpan and DefineHabit."""

from datetime import date
from uuid import uuid4

VALID_PERIODS = {"daily", "weekly"}

class TimeSpan:
    """"Represents the periodicity of a habit.
    Args:
        kind: 'daily' or 'weekly'.
    Raises:
        ValueError: If kind is invalid.
    """
    def __init__(self, kind: str):
        if kind not in VALID_PERIODS:
            raise ValueError("period must be 'daily' or 'weekly'")
        self.kind = kind  # 'daily' or 'weekly'

class DefineHabit:
    """
    Represents a single habit.

    Attributes:
        id: The id of the habit.
        name: The name of the habit.
        timespan: The timespan of the habit, 'daily' or 'weekly'.
        created_on: The date the habit was created, YYYY-MM-DD.
    """
    def __init__(self, name: str, timespan: TimeSpan, created_on: str | None = None, habit_id: str | None = None):
        self.id = habit_id or uuid4().hex
        self.name = name
        self.timespan = timespan
        self.created_on = created_on or date.today().isoformat()

    def store(self, db) -> None:
        """"Store this habit.
        Args:
            db: The database object.
        """
        from db import add_habit
        add_habit(db, self.id, self.name, self.timespan.kind, self.created_on)

    def check_off(self, db, d: str | None = None) -> None:
        """"Record a completion for this habit.
        Args:
            db: The database object.
            d: Optional date YYYY-MM-DD. Uses today if None.
        """
        from db import add_completion
        add_completion(db, self.id, d)


