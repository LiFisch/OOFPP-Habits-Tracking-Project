"""Analytics functions for listing and streaks."""

from datetime import date, timedelta
from typing import List, Tuple
from db import get_completions

# rows: List of (id, name, period, created_on)
def list_all(rows: List[Tuple[str, str, str, str]]) -> List[str]:
    """"Return the names of all habits.

    Args:
        rows: Iterable of (id, name, period, created_on).
    Returns:
        List of habit names.
    """
    return [name for _, name, _, _ in rows]


def list_by_periodicity(rows: List[Tuple[str, str, str, str]], kind: str) -> List[str]:
    """Return the names of all habits that match a given periodicity.
    Args:
        rows: Iterable of (id, name, period, created_on).
        kind: 'daily' or 'weekly'.
    Returns:
        List of habit names filtered by periodicity.
    """
    return [name for _, name, period, _ in rows if period == kind]


def _longest_daily_streak(dates: List[date], ref: date) -> int:
    """Compute longest daily streak."""
    if not dates:
        return 0

    sorted_dates = sorted(set(dates))

    best = 1
    cur = 1

    for prev, cur_date in zip(sorted_dates, sorted_dates[1:]):
        if (cur_date - prev).days == 1:
            cur += 1
        else:
            if cur > best:
                best = cur
            cur = 1

    if cur > best:
        best = cur

    return best


def _iso_week_start(d: date) -> date:
    """Return Monday of the ISO week of date d."""
    return d - timedelta(days=d.weekday())


def _longest_weekly_streak(dates: List[date], ref: date) -> int:
    """Compute longest weekly streak."""
    if not dates:
        return 0

    weeks = sorted({_iso_week_start(d) for d in dates})

    best = 1
    cur = 1

    for prev_week, cur_week in zip(weeks, weeks[1:]):
        if (cur_week - prev_week).days == 7:
            cur += 1
        else:
            if cur > best:
                best = cur
            cur = 1

    if cur > best:
        best = cur

    return best


def longest_streak_for(db, habit_row: Tuple[str, str, str, str], ref: date | None = None) -> int:
    """Compute longest streak for a single habit.

    Daily streaks count the longest run of consecutive calendar days
    with completions over the full history.

    Weekly streaks count the longest run of consecutive ISO weeks
    (Monday-based) with at least one completion in each week.

    Args:
        db: SQLite connection.
        habit_row: Tuple of (id, name, period, created_on).
        ref: Optional reference date for calculation.
    Returns:
        Length of longest streak.
    """
    hid, _name, period, _created = habit_row
    ref = ref or date.today()
    str_dates = get_completions(db, hid)
    dates = [date.fromisoformat(d) for d in str_dates]
    if period == "daily":
        return _longest_daily_streak(dates, ref)
    return _longest_weekly_streak(dates, ref)


def longest_streak_overall(db, rows: List[Tuple[str, str, str, str]]) -> Tuple[str, int]:
    """Return the habit name and length of the longest streak across all habits.
    Args:
        db: SQLite connection.
        rows: Iterable of (id, name, period, created_on).
    Returns:
        Tuple of (best_name, best_len).
    """
    best_len = 0
    best_name = ""
    for r in rows:
        cur = longest_streak_for(db, r)
        if cur > best_len:
            best_len = cur
            best_name = r[1]
    return best_name, best_len


