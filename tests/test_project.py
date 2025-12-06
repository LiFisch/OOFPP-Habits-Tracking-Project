import os
import shutil
import sqlite3
import sys
ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from db import (
    get_db,
    create_tables,
    get_habits,
    get_completions,
    add_habit,
    add_completion,
)
from analyze import (
    list_all,
    list_by_periodicity,
    longest_streak_for,
    longest_streak_overall,
)

FIXTURE_DB = os.path.join(ROOT_DIR, "fixtures", "predefined_test.db")


class TestWithFixtureDB:
    """Integration tests using the predefined fixture database."""

    def setup_method(self):
        """Copy fixtures/predefined_test.db to a fresh test.db for each test."""
        shutil.copy(FIXTURE_DB, "test.db")
        self.db = sqlite3.connect("test.db")
        self.db.execute("PRAGMA foreign_keys = ON;")

    def teardown_method(self):
        self.db.close()
        if os.path.exists("test.db"):
            os.remove("test.db")

    def test_predefined_habits_available(self):
        """5 predefined habits with daily and weekly periods."""
        rows = get_habits(self.db)
        assert len(rows) == 5

        periods = [p for _id, _n, p, _c in rows]
        assert any(p == "daily" for p in periods)
        assert any(p == "weekly" for p in periods)

    def test_completions_exist_for_each_habit(self):
        """Each predefined habit should have at least one completion entry."""
        rows = get_habits(self.db)
        for hid, name, _period, _created in rows:
            comps = get_completions(self.db, hid)
            assert len(comps) > 0, f"habit {name} has no completions"

    def test_analytics_list_functions(self):
        """Analytics list functions should return non-empty results."""
        rows = get_habits(self.db)

        all_names = list_all(rows)
        assert len(all_names) == 5

        daily_names = list_by_periodicity(rows, "daily")
        weekly_names = list_by_periodicity(rows, "weekly")

        assert len(daily_names) >= 1
        assert len(weekly_names) >= 1

    def test_longest_streak_overall_from_fixture(self):
        """Longest overall streak computed from fixture DB should be > 0."""
        rows = get_habits(self.db)
        best_name, best_len = longest_streak_overall(self.db, rows)
        assert best_len > 0
        assert isinstance(best_name, str)
        assert best_name != ""


class TestStreakCalculation:
    """Unit tests for streak logic using a fresh test database."""

    def setup_method(self):
        """Create a fresh test DB for streak-specific tests."""
        self.db = get_db("streak_test.db")
        create_tables(self.db)

    def teardown_method(self):
        self.db.close()
        if os.path.exists("streak_test.db"):
            os.remove("streak_test.db")

    def test_daily_longest_streak(self):
        """Longest daily streak is computed over the full history."""
        hid = "HDAILYTEST"
        add_habit(
            self.db,
            habit_id=hid,
            name="Daily test",
            period="daily",
            created_on="2025-01-01",
        )

        # completions on three consecutive days, then a gap, then two days
        dates = [
            "2025-01-01",
            "2025-01-02",
            "2025-01-03",
            "2025-01-05",
            "2025-01-06",
        ]
        for d in dates:
            add_completion(self.db, hid, d)

        habit_row = (hid, "Daily test", "daily", "2025-01-01")
        length = longest_streak_for(self.db, habit_row)
        # longest streak should be 3 (from 1st to 3rd)
        assert length == 3

    def test_weekly_longest_streak(self):
        """Longest weekly streak counts consecutive weeks correctly."""
        hid = "HWEEKTEST"
        add_habit(
            self.db,
            habit_id=hid,
            name="Weekly test",
            period="weekly",
            created_on="2025-01-01",
        )

        # completions in 3 consecutive weeks, then a gap, then 1 week
        week_dates = [
            "2025-01-05",  # week 1
            "2025-01-12",  # week 2
            "2025-01-19",  # week 3
            "2025-02-02",  # after a missing week
        ]
        for d in week_dates:
            add_completion(self.db, hid, d)

        habit_row = (hid, "Weekly test", "weekly", "2025-01-01")
        length = longest_streak_for(self.db, habit_row)
        # longest streak should be 3 (3 consecutive weeks)
        assert length == 3

    def test_longest_streak_overall_two_habits(self):
        """Overall longest streak returns the habit with the best run."""
        # daily habit with streak 2
        hid1 = "HDAILY2"
        add_habit(self.db, hid1, "Daily two", "daily", "2025-01-01")
        add_completion(self.db, hid1, "2025-01-01")
        add_completion(self.db, hid1, "2025-01-02")

        # weekly habit with streak 3
        hid2 = "HWEEK3"
        add_habit(self.db, hid2, "Weekly three", "weekly", "2025-01-01")
        add_completion(self.db, hid2, "2025-01-05")   # week 1
        add_completion(self.db, hid2, "2025-01-12")   # week 2
        add_completion(self.db, hid2, "2025-01-19")   # week 3

        rows = [
            (hid1, "Daily two", "daily", "2025-01-01"),
            (hid2, "Weekly three", "weekly", "2025-01-01"),
        ]

        best_name, best_len = longest_streak_overall(self.db, rows)
        assert best_name == "Weekly three"
        assert best_len == 3


