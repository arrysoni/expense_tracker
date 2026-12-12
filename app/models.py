from dataclasses import dataclass
from datetime import date
from enum import Enum


class Category(str, Enum):
    FOOD = "food"
    TRAVEL = "travel"
    OFFICE = "office"
    OTHER = "other"


@dataclass
class Expense:
    description: str
    amount_cents: int
    category: Category
    spent_on: date
    id: int | None = None
