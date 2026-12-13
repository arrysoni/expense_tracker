import sqlite3
from datetime import date

from app.models import Category, Expense


class ExpenseRepository:
    """The only class that talks to SQLite."""

    def __init__(self, db_path: str = "expenses.db"):
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        self.connection.execute(

            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                amount_cents INTEGER NOT NULL,
                category TEXT NOT NULL,
                spent_on TEXT NOT NULL
            )
            """
        )
        self.connection.commit()

    def add(self, expense: Expense) -> Expense:
        cursor = self.connection.execute(
            "INSERT INTO expenses (description, amount_cents, category, spent_on) "
            "VALUES (?, ?, ?, ?)",
            (
                expense.description,
                expense.amount_cents,
                expense.category.value,          # Category.FOOD -> "food"
                expense.spent_on.isoformat(),    # date -> "2026-12-12"
            ),
        )

        self.connection.commit()
        expense.id = cursor.lastrowid            # the id SQLite just assigned
        return expense

    def get_by_id(self, expense_id: int) -> Expense | None:

        row = self.connection.execute(
            "SELECT * FROM expenses WHERE id = ?", (expense_id,)
        ).fetchone()

        if row is None:
            return None

        return self._row_to_expense(row)

    def list_all(self) -> list[Expense]:
        rows = self.connection.execute(
            "SELECT * FROM expenses ORDER BY spent_on"
        ).fetchall()

        return [self._row_to_expense(row) for row in rows]

    def delete(self, expense_id: int) -> bool:
        cursor = self.connection.execute(
            "DELETE FROM expenses WHERE id = ?", (expense_id,)
        )
        self.connection.commit()
        return cursor.rowcount > 0               # True if a row was actually deleted

    @staticmethod
    def _row_to_expense(row: sqlite3.Row) -> Expense:
        return Expense(
            id=row["id"],
            description=row["description"],
            amount_cents=row["amount_cents"],
            # "food" -> Category.FOOD
            category=Category(row["category"]),
            spent_on=date.fromisoformat(
                row["spent_on"]),  # "2026-12-12" -> date
        )
