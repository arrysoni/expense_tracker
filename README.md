# Expense Tracker

A command-line app for recording expenses, with input validation and SQLite persistence.

## How to run

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 -m app.main add "Team lunch" 2450 food
python3 -m app.main add "Taxi" 1800 travel --date 2026-12-11
python3 -m app.main list
python3 -m app.main total
python3 -m app.main delete 1
```

Amounts are entered in cents (`2450` = $24.50). Categories: food, travel, office, other.

## How to test

```bash
python3 -m pytest -v
```

## Project structure

```
app/
├── models.py       # Expense dataclass and Category enum
├── exceptions.py   # ExpenseTrackerError → ValidationError, NotFoundError
├── repository.py   # all SQLite access (Repository pattern)
├── service.py      # business rules and validation
└── main.py         # CLI: parses input, calls the service, prints results
tests/
└── test_service.py
```

Each layer only calls the one below it: `main → service → repository → SQLite`.

## Design decisions

- **Layered structure.** Rules live only in the service and SQL only in the repository, so either can change without touching the other.
- **Repository pattern.** The service never sees SQL, so swapping SQLite for another database would only change `repository.py`.
- **Dependency injection.** The service receives its repository, so tests use a fresh in-memory database (`:memory:`) per test.
- **Money stored as integer cents.** Floats can't represent money exactly (`0.1 + 0.2 != 0.3`).
- **Custom exception hierarchy.** The CLI catches one base class (`ExpenseTrackerError`) for all expected errors; real bugs still surface.
- **SQLite.** Built into Python, zero setup, a single file. Enough for a single-user tool.

## Assumptions

- Single user, run locally.
- Duplicate expenses are allowed (two identical purchases on one day are realistic).
- Future dates are rejected; past dates are allowed.
- Category input is case-insensitive and surrounding whitespace is trimmed.

## Tradeoffs

- CLI instead of a REST API: simpler, and no networking requirement in the problem.
- No update/edit command: kept scope to add, list, delete and total.
- One SQLite connection per run: fine for a CLI, not for concurrent users.

## Next steps

- Edit an existing expense.
- Filter the list by category or date range.
- Repository tests against a temporary file database.
- A REST API (FastAPI) on top of the same service layer, with no changes to the service.
