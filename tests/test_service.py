from datetime import date, timedelta

import pytest

from app.exceptions import NotFoundError, ValidationError
from app.models import Category
from app.repository import ExpenseRepository
from app.service import ExpenseService

VALID_DATE = date(2026, 12, 1)


@pytest.fixture
def service():
    """A fresh service with an empty in-memory database for every test."""
    return ExpenseService(ExpenseRepository(":memory:"))


# ---------- happy path ----------

def test_add_expense_saves_and_assigns_id(service):
    expense = service.add_expense("Team lunch", 2450, "food", VALID_DATE)

    assert expense.id == 1
    assert service.get_expense(1) == expense


def test_add_expense_cleans_description_and_category(service):
    expense = service.add_expense("  Team lunch  ", 2450, "FOOD", VALID_DATE)

    assert expense.description == "Team lunch"
    assert expense.category == Category.FOOD


def test_total_spent_adds_all_amounts(service):
    service.add_expense("Lunch", 2450, "food", VALID_DATE)
    service.add_expense("Taxi", 1800, "travel", VALID_DATE)

    assert service.total_spent_cents() == 4250


def test_delete_removes_expense(service):
    expense = service.add_expense("Lunch", 2450, "food", VALID_DATE)

    service.delete_expense(expense.id)

    assert service.list_expenses() == []


# ---------- validation ----------

def test_empty_description_is_rejected(service):
    with pytest.raises(ValidationError):
        service.add_expense("   ", 500, "food", VALID_DATE)


@pytest.mark.parametrize("bad_amount", [0, -500])
def test_non_positive_amount_is_rejected(service, bad_amount):
    with pytest.raises(ValidationError):
        service.add_expense("Taxi", bad_amount, "travel", VALID_DATE)


def test_unknown_category_is_rejected(service):
    with pytest.raises(ValidationError, match="Unknown category"):
        service.add_expense("Taxi", 500, "banana", VALID_DATE)


def test_future_date_is_rejected(service):
    tomorrow = date.today() + timedelta(days=1)

    with pytest.raises(ValidationError):
        service.add_expense("Taxi", 500, "travel", tomorrow)


def test_rejected_expense_is_not_saved(service):
    with pytest.raises(ValidationError):
        service.add_expense("Taxi", -500, "travel", VALID_DATE)

    assert service.list_expenses() == []


# ---------- not found ----------

def test_get_missing_expense_raises_not_found(service):
    with pytest.raises(NotFoundError):
        service.get_expense(99)


def test_delete_missing_expense_raises_not_found(service):
    with pytest.raises(NotFoundError):
        service.delete_expense(99)