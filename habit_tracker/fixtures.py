"""Deterministic five-habit, four-week fixture data."""

from datetime import datetime, timedelta
from typing import Dict, Iterable, List

from .models import Completion, Habit
from .repository import SQLiteHabitRepository


FIXTURE_START = datetime(2026, 6, 1, 8, 0, 0)


def _daily_offsets(excluded: Iterable[int]) -> List[int]:
    excluded_set = set(excluded)
    return [day for day in range(28) if day not in excluded_set]


PREDEFINED = (
    ("Drink water", "Eight glasses throughout the day", "daily", range(28)),
    ("Read 20 minutes", "Read a book without notifications", "daily", _daily_offsets([6, 13, 20])),
    ("Morning stretch", "Ten-minute mobility routine", "daily", _daily_offsets([4, 5, 11, 12, 18, 19, 25, 26])),
    ("Weekly review", "Review goals every Sunday", "weekly", [6, 13, 20, 27]),
    ("Call family", "One meaningful family call", "weekly", [6, 20, 27]),
)


def seed_predefined_data(repository: SQLiteHabitRepository) -> bool:
    """Insert the required fixture once; return whether seeding occurred."""

    if repository.list_habits():
        return False

    created: Dict[str, Habit] = {}
    for name, description, periodicity, _ in PREDEFINED:
        created[name] = repository.add_habit(
            Habit(
                name=name,
                description=description,
                periodicity=periodicity,
                created_at=FIXTURE_START,
            )
        )

    for name, _, _, offsets in PREDEFINED:
        habit = created[name]
        for offset in offsets:
            repository.add_completion(
                Completion(
                    habit_id=habit.id or 0,
                    completed_at=FIXTURE_START + timedelta(days=offset, hours=11),
                )
            )
    return True
