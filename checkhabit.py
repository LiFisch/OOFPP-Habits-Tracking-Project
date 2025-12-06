"""Perform a check-off action for a habit id."""

from typing import Optional
from db import add_completion

class CheckHabit:
    """Helper to check off a habit by id."""
    def __init__(self, habit_id: str):
        self.habit_id = habit_id

    def check(self, db, d: Optional[str] = None) -> None:
        add_completion(db, self.habit_id, d)


