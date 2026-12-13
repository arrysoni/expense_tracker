from datetime import date

from app.exceptions import NotFoundError, ValidationError
from app.models import Category, Expense
from app.repository import ExpenseRepository

MAX_DESCRIPTION_LENGTH = 100

class ExpenseService:

    """Business rules for expenses. Knows nothing about SQL or the CLI."""

    def __init__(self, repository: ExpenseRepository):
        self.repository = repository   # passed in, not created here (see below)

    def add_expense(
        self, description: str, amount_cents: int, category: str, spent_on: date
    ) -> Expense:
        clean_description = self._validate_description(description)
        self._validate_amount(amount_cents)
        valid_category = self._parse_category(category)
        self._validate_date(spent_on)

        expense = Expense(clean_description, amount_cents, valid_category, spent_on)
        return self.repository.add(expense)

    def get_expense(self, expense_id: int) -> Expense:
        expense = self.repository.get_by_id(expense_id)
        if expense is None:
            raise NotFoundError(f"No expense with id {expense_id}")
        return expense

    def list_expenses(self) -> list[Expense]:
        return self.repository.list_all()

    def delete_expense(self, expense_id: int) -> None:
        was_deleted = self.repository.delete(expense_id)
        if not was_deleted:
            raise NotFoundError(f"No expense with id {expense_id}")

    def total_spent_cents(self) -> int:
        return sum(expense.amount_cents for expense in self.repository.list_all())

    # ---------- validation helpers (internal) ----------

    @staticmethod
    def _validate_description(description: str) -> str:
        clean_description = description.strip()
        if not clean_description:
            raise ValidationError("Description cannot be empty")
        if len(clean_description) > MAX_DESCRIPTION_LENGTH:
            raise ValidationError(
                f"Description must be {MAX_DESCRIPTION_LENGTH} characters or fewer"
            )
        return clean_description

    @staticmethod
    def _validate_amount(amount_cents: int) -> None:
        if not isinstance(amount_cents, int):
            raise ValidationError("Amount must be a whole number of cents")
        if amount_cents <= 0:
            raise ValidationError("Amount must be greater than 0")

    @staticmethod
    def _parse_category(category: str) -> Category:
        try:
            return Category(category.strip().lower())
        except ValueError:
            allowed = ", ".join(option.value for option in Category)
            raise ValidationError(f"Unknown category '{category}'. Choose from: {allowed}")

    @staticmethod
    def _validate_date(spent_on: date) -> None:
        if spent_on > date.today():
            raise ValidationError("Date cannot be in the future")