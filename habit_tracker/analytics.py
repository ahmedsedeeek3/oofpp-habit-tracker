"""Pure functions for filtering habits and calculating streaks.

These functions read their inputs and return new values. They do not write to
SQLite, prompt the user, print output, or mutate domain objects.
"""

from datetime import date, timedelta
from typing import Iterable, List, Optional, Sequence, Tuple

from .models import Completion, Habit


def all_current_habits(habits: Iterable[Habit]) -> List[Habit]:
    """Return a new list containing all habits currently supplied."""

    return list(habits)


def filter_by_periodicity(
    habits: Iterable[Habit], periodicity: str
) -> List[Habit]:
    """Return habits matching ``daily`` or ``weekly`` without side effects."""

    expected = periodicity.strip().lower()
    return [habit for habit in habits if habit.periodicity == expected]


def _period_start(moment: date, periodicity: str) -> date:
    if periodicity == "daily":
        return moment
    return moment - timedelta(days=moment.weekday())


def longest_streak_for_habit(
    habit: Habit, completions: Iterable[Completion]
) -> int:
    """Calculate the longest sequence of completed periods for one habit."""

    if habit.id is None:
        return 0
    periods = sorted(
        {
            _period_start(item.completed_at.date(), habit.periodicity)
            for item in completions
            if item.habit_id == habit.id
        }
    )
    if not periods:
        return 0

    expected_step = timedelta(days=1 if habit.periodicity == "daily" else 7)
    longest = current = 1
    for previous, current_period in zip(periods, periods[1:]):
        if current_period - previous == expected_step:
            current += 1
        else:
            current = 1
        longest = max(longest, current)
    return longest


def longest_streak_overall(
    habits: Sequence[Habit], completions: Iterable[Completion]
) -> Tuple[Optional[Habit], int]:
    """Return the habit with the longest streak and the streak length."""

    completion_list = list(completions)
    results = [
        (habit, longest_streak_for_habit(habit, completion_list))
        for habit in habits
    ]
    if not results:
        return None, 0
    return max(results, key=lambda result: result[1])
