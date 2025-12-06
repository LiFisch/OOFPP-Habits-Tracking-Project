"""CLI entry point for creating, listing, checking off, analyzing, and deleting habits."""

import questionary
from datetime import date
from db import get_db, create_tables, get_habits, delete_habit
from habit import DefineHabit, TimeSpan
from checkhabit import CheckHabit
from analyze import (
    list_all,
    list_by_periodicity,
    longest_streak_for,
    longest_streak_overall,
)

def select_habit_id(db) -> str | None:
    """Prompt the user to pick a habit id, or return None if none exist."""
    rows = get_habits(db)
    if not rows:
        print("No habits yet.")
        return None
    choices = [questionary.Choice(title=f"{name} ({period})", value=hid) for hid, name, period, _ in rows]
    return questionary.select("Choose a habit:", choices=choices).ask()

def create_flow(db):
    """Create a new habit and persist it."""
    name = questionary.text("Habit name:").ask()
    period = questionary.select("Periodicity:", choices=["daily", "weekly"]).ask()
    habit = DefineHabit(name=name, timespan=TimeSpan(period))
    habit.store(db)
    print(f"Created habit: {name} [{period}]")

def list_flow(db):
    """List all habits."""
    rows = get_habits(db)
    if not rows:
        print("No habits yet.")
        return
    print("\nHabits")
    print("------")
    for _id, name, period, created in rows:
        print(f"- {name} [{period}] created {created}")

def checkoff_flow(db):
    """Record a completion for a selected habit."""
    hid = select_habit_id(db)
    if not hid:
        return
    use_today = questionary.confirm("Check off today?").ask()
    d = date.today().isoformat() if use_today else questionary.text("Date YYYY-MM-DD:").ask()
    rows = get_habits(db)
    lookup = {r[0]: (r[1], r[2]) for r in rows}
    name, period = lookup[hid]
    CheckHabit(habit_id=hid).check(db,d)
    print(f"Checked off {name} on {d}.")

def analyze_flow(db):
    """Compute and display analytics results."""
    rows = get_habits(db)
    if not rows:
        print("No habits to analyze.")
        return
    print("\nAnalytics")
    print("---------")
    # all habits
    all_list = list_all(rows)
    print("All habits:", ", ".join(all_list))
    # by periodicity
    for kind in ("daily", "weekly"):
        subset = list_by_periodicity(rows, kind)
        print(f"{kind.capitalize()} habits:", ", ".join(subset) if subset else "none")
    # longest per habit
    # compute streaks for each habit and pick best
    best_name, best_len = longest_streak_overall(db, rows)
    print(f"Longest streak overall: {best_len} ({best_name})")
    # longest streak for a chosen habit
    show_one = questionary.confirm("Show longest streak for a specific habit?").ask()
    if show_one:
        choices = [questionary.Choice(title=f"{name} ({period})", value=idx)
                   for idx, (_id, name, period, _created) in enumerate(rows)]
        pick = questionary.select("Pick a habit:", choices=choices).ask()
        target = rows[pick]
        length = longest_streak_for(db, target)
        print(f"Longest streak for {target[1]}: {length}")

def delete_flow(db):
    """Delete a selected habit and its data."""
    rows = get_habits(db)
    if not rows:
        print("No habits to delete.")
        return
    choices = [questionary.Choice(title=f"{name} ({period})", value=hid) for hid, name, period, _ in rows]
    hid = questionary.select("Select habit to delete:", choices=choices).ask()
    confirm = questionary.confirm("Really delete this habit and its completions?").ask()
    if confirm:
        delete_habit(db, hid)
        print("Deleted.")
    else:
        print("Cancelled.")

def main():
    """Run the CLI loop."""
    db = get_db("main.db")
    create_tables(db)
    stop = False
    while not stop:
        choice = questionary.select(
            "What do you want to do?",
            choices=["Create", "List", "Check-off", "Analyze", "Delete", "Exit"]
        ).ask()
        if choice == "Create":
            create_flow(db)
        elif choice == "List":
            list_flow(db)
        elif choice == "Check-off":
            checkoff_flow(db)
        elif choice == "Analyze":
            analyze_flow(db)
        elif choice == "Delete":
            delete_flow(db)
        else:
            print("Bye!")
            stop = True

if __name__ == "__main__":
    main()


