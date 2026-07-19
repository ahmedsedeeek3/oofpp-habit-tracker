"""Unit tests for the functional analytics module."""

import unittest
from datetime import datetime

from habit_tracker.analytics import (
    all_current_habits,
    filter_by_periodicity,
    longest_streak_for_habit,
    longest_streak_overall,
)
from habit_tracker.models import Completion, Habit


class AnalyticsTests(unittest.TestCase):
    def test_all_current_habits_returns_new_list(self) -> None:
        habits = [Habit(id=1, name="Water", periodicity="daily")]

        result = all_current_habits(iter(habits))

        self.assertEqual(result, habits)
        self.assertIsNot(result, habits)

    def test_filter_by_periodicity_returns_new_filtered_list(self) -> None:
        daily = Habit(id=1, name="Water", periodicity="daily")
        weekly = Habit(id=2, name="Review", periodicity="weekly")
        habits = [daily, weekly]

        result = filter_by_periodicity(habits, "DAILY")

        self.assertEqual(result, [daily])
        self.assertEqual(habits, [daily, weekly])
        self.assertIsNot(result, habits)

    def test_daily_streak_ignores_duplicate_events_in_one_day(self) -> None:
        habit = Habit(id=1, name="Water", periodicity="daily")
        events = [
            Completion(1, datetime(2026, 6, 1, 8)),
            Completion(1, datetime(2026, 6, 1, 20)),
            Completion(1, datetime(2026, 6, 2, 8)),
            Completion(1, datetime(2026, 6, 3, 8)),
            Completion(1, datetime(2026, 6, 5, 8)),
        ]

        self.assertEqual(longest_streak_for_habit(habit, events), 3)

    def test_weekly_streak_groups_events_by_calendar_week(self) -> None:
        habit = Habit(id=7, name="Review", periodicity="weekly")
        events = [
            Completion(7, datetime(2026, 6, 1, 8)),
            Completion(7, datetime(2026, 6, 7, 8)),
            Completion(7, datetime(2026, 6, 8, 8)),
            Completion(7, datetime(2026, 6, 15, 8)),
        ]

        self.assertEqual(longest_streak_for_habit(habit, events), 3)

    def test_overall_streak_returns_winning_habit(self) -> None:
        daily = Habit(id=1, name="Water", periodicity="daily")
        weekly = Habit(id=2, name="Review", periodicity="weekly")
        events = [
            Completion(1, datetime(2026, 6, 1)),
            Completion(1, datetime(2026, 6, 2)),
            Completion(2, datetime(2026, 6, 1)),
        ]

        habit, streak = longest_streak_overall([weekly, daily], events)

        self.assertEqual(habit, daily)
        self.assertEqual(streak, 2)

    def test_no_completions_produces_zero_streak(self) -> None:
        habit = Habit(id=1, name="Water", periodicity="daily")
        self.assertEqual(longest_streak_for_habit(habit, []), 0)

    def test_overall_streak_with_no_habits_returns_empty_result(self) -> None:
        self.assertEqual(longest_streak_overall([], []), (None, 0))


if __name__ == "__main__":
    unittest.main()
