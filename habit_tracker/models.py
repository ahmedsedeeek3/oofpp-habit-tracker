"""Domain objects used by the habit tracker."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


VALID_PERIODICITIES = ("daily", "weekly")


@dataclass(frozen=True)
class Habit:
    """A recurring task that should be completed daily or weekly."""

    name: str
    periodicity: str
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    id: Optional[int] = None

    def __post_init__(self) -> None:
        cleaned_name = self.name.strip()
        cleaned_periodicity = self.periodicity.strip().lower()
        if not cleaned_name:
            raise ValueError("Habit name must not be empty.")
        if cleaned_periodicity not in VALID_PERIODICITIES:
            raise ValueError("Periodicity must be 'daily' or 'weekly'.")
        object.__setattr__(self, "name", cleaned_name)
        object.__setattr__(self, "periodicity", cleaned_periodicity)
        object.__setattr__(self, "description", self.description.strip())


@dataclass(frozen=True)
class Completion:
    """An immutable event recording when one habit was checked off."""

    habit_id: int
    completed_at: datetime = field(default_factory=datetime.now)
    id: Optional[int] = None

    def __post_init__(self) -> None:
        if self.habit_id < 1:
            raise ValueError("habit_id must be a positive database identifier.")
