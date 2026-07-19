"""Interactive command-line interface for the offline habit tracker."""

import argparse
from pathlib import Path
from typing import Iterable

from .fixtures import seed_predefined_data
from .models import Habit
from .repository import SQLiteHabitRepository
from .service import HabitService


def _print_habits(habits: Iterable[Habit]) -> None:
    print("\nID  Period   Habit")
    print("--  -------  ------------------------------")
    for habit in habits:
        print("{:<3} {:<8} {}".format(habit.id, habit.periodicity, habit.name))


def run_menu(service: HabitService) -> None:
    """Run the customer-facing habit management workflow."""

    while True:
        print(
            "\nHabit Tracker\n"
            "1 Create habit\n2 Check off habit\n3 View habits\n"
            "4 View analytics\n5 Edit habit\n6 Delete habit\n0 Exit"
        )
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                name = input("Habit name: ")
                description = input("Description (optional): ")
                periodicity = input("Periodicity (daily/weekly): ")
                habit = service.create_habit(name, periodicity, description)
                print("Created habit #{}: {}".format(habit.id, habit.name))
            elif choice == "2":
                _print_habits(service.list_habits())
                habit_id = int(input("Habit ID to check off: "))
                event = service.complete_habit(habit_id)
                print("Saved completion at {}.".format(event.completed_at.isoformat(timespec="seconds")))
            elif choice == "3":
                periodicity = input("Filter daily/weekly, or press Enter for all: ").strip()
                _print_habits(service.list_habits(periodicity or None))
            elif choice == "4":
                summary = service.summary()
                best = summary["best_habit"]
                print("\nTracked habits: {}".format(summary["habit_count"]))
                print("Saved completions: {}".format(summary["completion_count"]))
                if best:
                    print(
                        "Longest streak: {} period(s) - {}".format(
                            summary["best_streak"], best.name
                        )
                    )
            elif choice == "5":
                _print_habits(service.list_habits())
                habit_id = int(input("Habit ID to edit: "))
                name = input("New habit name: ")
                description = input("New description (optional): ")
                periodicity = input("New periodicity (daily/weekly): ")
                habit = service.edit_habit(habit_id, name, periodicity, description)
                print("Updated habit #{}: {}".format(habit.id, habit.name))
            elif choice == "6":
                _print_habits(service.list_habits())
                habit_id = int(input("Habit ID to delete: "))
                print("Deleted." if service.delete_habit(habit_id) else "Habit not found.")
            elif choice == "0":
                print("Goodbye.")
                return
            else:
                print("Please choose a number from 0 to 6.")
        except (ValueError, TypeError) as error:
            print("Could not complete that action: {}".format(error))


def main() -> None:
    """Initialize the selected database and start the interactive CLI."""

    parser = argparse.ArgumentParser(description="Offline Python habit tracker")
    parser.add_argument(
        "--database",
        default="habit_tracker.db",
        help="path to the local SQLite file (default: habit_tracker.db)",
    )
    parser.add_argument(
        "--no-fixtures",
        action="store_true",
        help="start an empty database instead of loading the five sample habits",
    )
    args = parser.parse_args()

    repository = SQLiteHabitRepository(Path(args.database))
    repository.create_schema()
    if not args.no_fixtures:
        seed_predefined_data(repository)
    run_menu(HabitService(repository))
