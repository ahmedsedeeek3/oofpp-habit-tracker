"""SQLite persistence boundary for habits and completion events."""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Union

from .models import Completion, Habit


class SQLiteHabitRepository:
    """Store and retrieve domain objects from one local SQLite file."""

    def __init__(self, database_path: Union[str, Path]) -> None:
        self.database_path = str(database_path)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_schema(self) -> None:
        """Create both tables and their relationship when absent."""

        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS habits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    periodicity TEXT NOT NULL CHECK(periodicity IN ('daily', 'weekly')),
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS completions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    habit_id INTEGER NOT NULL,
                    completed_at TEXT NOT NULL,
                    FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE,
                    UNIQUE (habit_id, completed_at)
                );
                """
            )

    def add_habit(self, habit: Habit) -> Habit:
        """Insert one habit and return it with its database identifier."""

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO habits (name, description, periodicity, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    habit.name,
                    habit.description,
                    habit.periodicity,
                    habit.created_at.isoformat(),
                ),
            )
        return Habit(
            id=cursor.lastrowid,
            name=habit.name,
            description=habit.description,
            periodicity=habit.periodicity,
            created_at=habit.created_at,
        )

    def get_habit(self, habit_id: int) -> Optional[Habit]:
        """Load one habit or return ``None`` if the identifier is unknown."""

        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM habits WHERE id = ?", (habit_id,)
            ).fetchone()
        return self._habit_from_row(row) if row else None

    def list_habits(self) -> List[Habit]:
        """Load all habits in creation order."""

        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM habits ORDER BY created_at, id"
            ).fetchall()
        return [self._habit_from_row(row) for row in rows]

    def update_habit(self, habit: Habit) -> Optional[Habit]:
        """Update an existing habit and return it, or ``None`` if absent."""

        if habit.id is None:
            raise ValueError("A stored habit needs an identifier before editing.")
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE habits
                SET name = ?, description = ?, periodicity = ?
                WHERE id = ?
                """,
                (habit.name, habit.description, habit.periodicity, habit.id),
            )
        return habit if cursor.rowcount > 0 else None

    def delete_habit(self, habit_id: int) -> bool:
        """Delete a habit; related completion events cascade automatically."""

        with self._connect() as connection:
            cursor = connection.execute("DELETE FROM habits WHERE id = ?", (habit_id,))
        return cursor.rowcount > 0

    def add_completion(self, completion: Completion) -> Completion:
        """Persist one check-off event in the ``completions`` table."""

        try:
            with self._connect() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO completions (habit_id, completed_at)
                    VALUES (?, ?)
                    """,
                    (completion.habit_id, completion.completed_at.isoformat()),
                )
        except sqlite3.IntegrityError as error:
            raise ValueError("Completion could not be stored.") from error
        return Completion(
            id=cursor.lastrowid,
            habit_id=completion.habit_id,
            completed_at=completion.completed_at,
        )

    def list_completions(self, habit_id: Optional[int] = None) -> List[Completion]:
        """Load all events, optionally restricted to one habit."""

        query = "SELECT * FROM completions"
        parameters = ()
        if habit_id is not None:
            query += " WHERE habit_id = ?"
            parameters = (habit_id,)
        query += " ORDER BY completed_at, id"
        with self._connect() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [
            Completion(
                id=row["id"],
                habit_id=row["habit_id"],
                completed_at=datetime.fromisoformat(row["completed_at"]),
            )
            for row in rows
        ]

    @staticmethod
    def _habit_from_row(row: sqlite3.Row) -> Habit:
        return Habit(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            periodicity=row["periodicity"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )
