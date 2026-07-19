"""Integration tests for SQLite persistence and service use cases."""

import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from habit_tracker.fixtures import seed_predefined_data
from habit_tracker.repository import SQLiteHabitRepository
from habit_tracker.service import HabitService


class RepositoryServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        path = Path(self.temp_directory.name) / "test.db"
        self.repository = SQLiteHabitRepository(path)
        self.repository.create_schema()
        self.service = HabitService(self.repository)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_create_habit_survives_new_repository_instance(self) -> None:
        created = self.service.create_habit("Walk", "daily", "Twenty minutes")

        reopened = SQLiteHabitRepository(self.repository.database_path)
        loaded = reopened.get_habit(created.id or 0)

        self.assertEqual(loaded, created)

    def test_check_off_is_inserted_into_completions_table(self) -> None:
        habit = self.service.create_habit("Walk", "daily")
        moment = datetime(2026, 7, 13, 9, 30)

        saved = self.service.complete_habit(habit.id or 0, moment)
        events = self.repository.list_completions(habit.id)

        self.assertEqual(events, [saved])
        self.assertEqual(events[0].completed_at, moment)

    def test_edit_habit_persists_changes_and_keeps_history(self) -> None:
        habit = self.service.create_habit("Walk", "daily", "Twenty minutes")
        moment = datetime(2026, 7, 13, 9, 30)
        self.service.complete_habit(habit.id or 0, moment)

        edited = self.service.edit_habit(
            habit.id or 0, "Long walk", "weekly", "One hour"
        )

        self.assertEqual(edited.name, "Long walk")
        self.assertEqual(edited.periodicity, "weekly")
        self.assertEqual(self.repository.get_habit(habit.id or 0), edited)
        completions = self.repository.list_completions(habit.id)
        self.assertEqual(len(completions), 1)
        self.assertEqual(completions[0].completed_at, moment)

    def test_editing_unknown_habit_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "does not exist"):
            self.service.edit_habit(999, "Walk", "daily")

    def test_completing_unknown_habit_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "does not exist"):
            self.service.complete_habit(999)

    def test_deleting_habit_cascades_to_completion_events(self) -> None:
        habit = self.service.create_habit("Walk", "daily")
        self.service.complete_habit(habit.id or 0, datetime(2026, 7, 13))

        self.assertTrue(self.service.delete_habit(habit.id or 0))

        self.assertEqual(self.repository.list_completions(), [])

    def test_fixture_has_five_habits_and_four_weeks_of_events(self) -> None:
        self.assertTrue(seed_predefined_data(self.repository))

        summary = self.service.summary()

        self.assertEqual(summary["habit_count"], 5)
        self.assertEqual(summary["daily_count"], 3)
        self.assertEqual(summary["weekly_count"], 2)
        self.assertEqual(summary["completion_count"], 80)
        self.assertEqual(summary["best_streak"], 28)

    def test_fixture_seeding_is_idempotent(self) -> None:
        self.assertTrue(seed_predefined_data(self.repository))
        self.assertFalse(seed_predefined_data(self.repository))
        self.assertEqual(len(self.repository.list_habits()), 5)


if __name__ == "__main__":
    unittest.main()
