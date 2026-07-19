# Offline Habit Tracker

This repository implements the IU OOFPP portfolio habit tracker with object-oriented domain and service classes, pure functional analytics, an interactive CLI, and local SQLite persistence.

## Requirements

- Python 3.7 or later
- No third-party runtime packages

## Run the application

From the repository root:

```bash
python3 -m habit_tracker
```

The first run creates `habit_tracker.db` locally and loads five predefined habits with four weeks of deterministic completion data. SQLite is embedded and works offline; no server or internet connection is used.

To use a different database file:

```bash
python3 -m habit_tracker --database my_habits.db
```

To start with no fixture data:

```bash
python3 -m habit_tracker --database empty.db --no-fixtures
```

The menu supports creating, editing, checking off, listing, filtering, analysing, and deleting habits. Checking off a habit creates an immutable `Completion` event and persists it through `SQLiteHabitRepository.add_completion()` into the `completions` table.

## Run the tests

```bash
python3 -m unittest discover -v
```

The 15 tests use temporary SQLite files and cover creation, editing, deletion, daily and weekly streak calculations, all four analytics functions, persistence, completion insertion, foreign-key cascade deletion, and four-week fixture loading.

## Screenshots

![Passing unit test suite](screenshots/unit-tests.svg)

![Seeded application analytics](screenshots/analytics-result.svg)

## Portfolio checklist

- GitHub-ready, unzipped source with no generated database or cache files
- Modular package with domain, repository, service, analytics, fixture, and CLI modules
- Docstrings on modules, public classes, and public functions
- Four pure analytics functions: list all habits, filter by periodicity, longest streak for one habit, and longest streak overall
- Period-aware streaks: consecutive calendar days for daily habits and consecutive ISO-style Monday-based weeks for weekly habits
- Five predefined habits with 28 days (four weeks) of deterministic time-series data
- Unit tests for creation, editing, deletion, persistence, fixtures, and every analytics function

## Project structure

```text
habit_tracker/
  models.py       Habit and Completion domain classes
  repository.py   SQLite schema and persistence operations
  service.py      application use cases
  analytics.py    pure filtering and streak functions
  fixtures.py     five predefined habits and four-week test data
  cli.py          interactive customer workflow
tests/            unit and integration tests
screenshots/      captured test and analytics results
```

## Data model

The local SQLite file contains two related tables:

- `habits`: `id`, `name`, `description`, `periodicity`, `created_at`
- `completions`: `id`, `habit_id`, `completed_at`

`completions.habit_id` is a foreign key to `habits.id`. The event log preserves every check-off timestamp required for streak analysis, and deleting a habit removes its related events with `ON DELETE CASCADE`.
