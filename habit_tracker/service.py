"""Use-case layer connecting the CLI, repository, and pure analytics."""

from datetime import datetime
from typing import Dict, List, Optional, Tuple

from . import analytics
from .models import Completion, Habit
from .repository import SQLiteHabitRepository


class HabitService:
    """Coordinate validation, domain creation, persistence, and analysis."""

    def __init__(self, repository: SQLiteHabitRepository) -> None:
        self.repository = repository

    def create_habit(
        self, name: str, periodicity: str, description: str = ""
    ) -> Habit:
        return self.repository.add_habit(
            Habit(name=name, periodicity=periodicity, description=description)
        )

    def delete_habit(self, habit_id: int) -> bool:
        return self.repository.delete_habit(habit_id)

    def edit_habit(
        self, habit_id: int, name: str, periodicity: str, description: str = ""
    ) -> Habit:
        """Validate and persist changes while retaining history and identity."""

        existing = self.repository.get_habit(habit_id)
        if existing is None:
            raise ValueError("Habit does not exist.")
        updated = Habit(
            id=existing.id,
            name=name,
            description=description,
            periodicity=periodicity,
            created_at=existing.created_at,
        )
        return self.repository.update_habit(updated) or updated

    def complete_habit(
        self, habit_id: int, completed_at: Optional[datetime] = None
    ) -> Completion:
        if self.repository.get_habit(habit_id) is None:
            raise ValueError("Habit does not exist.")
        event = Completion(
            habit_id=habit_id,
            completed_at=completed_at or datetime.now(),
        )
        return self.repository.add_completion(event)

    def list_habits(self, periodicity: Optional[str] = None) -> List[Habit]:
        habits = self.repository.list_habits()
        if periodicity is None:
            return analytics.all_current_habits(habits)
        return analytics.filter_by_periodicity(habits, periodicity)

    def habit_streak(self, habit_id: int) -> int:
        habit = self.repository.get_habit(habit_id)
        if habit is None:
            raise ValueError("Habit does not exist.")
        return analytics.longest_streak_for_habit(
            habit, self.repository.list_completions(habit_id)
        )

    def overall_streak(self) -> Tuple[Optional[Habit], int]:
        return analytics.longest_streak_overall(
            self.repository.list_habits(), self.repository.list_completions()
        )

    def summary(self) -> Dict[str, object]:
        habits = self.list_habits()
        best_habit, best_streak = self.overall_streak()
        return {
            "habit_count": len(habits),
            "daily_count": len(analytics.filter_by_periodicity(habits, "daily")),
            "weekly_count": len(analytics.filter_by_periodicity(habits, "weekly")),
            "completion_count": len(self.repository.list_completions()),
            "best_habit": best_habit,
            "best_streak": best_streak,
        }
