import argparse
import sys
from datetime import date

from app.exceptions import ExpenseTrackerError
from app.repository import ExpenseRepository
from app.service import ExpenseService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track your expenses")
    commands = parser.add_subparsers(dest="command", required=True)

    add_command = commands.add_parser("add", help="Add an expense")
    add_command.add_argument("description")
    add_command.add_argument("amount_cents", type=int)
    add_command.add_argument("category")
    add_command.add_argument(
        "--date",
        type=date.fromisoformat,          # turns "2026-12-12" into a date object
        default=date.today(),
        help="YYYY-MM-DD (default: today)",
    )

    commands.add_parser("list", help="List all expenses")
    commands.add_parser("total", help="Show total spent")

    delete_command = commands.add_parser("delete", help="Delete an expense by id")
    delete_command.add_argument("expense_id", type=int)

    return parser


def format_cents(amount_cents: int) -> str:
    dollars, cents = divmod(amount_cents, 100)    # 2450 -> (24, 50), no floats
    return f"${dollars}.{cents:02d}"


def main() -> None:
    args = build_parser().parse_args()
    service = ExpenseService(ExpenseRepository("expenses.db"))   # wiring happens here

    try:
        if args.command == "add":
            expense = service.add_expense(
                args.description, args.amount_cents, args.category, args.date
            )
            print(f"Added expense #{expense.id}: {expense.description} "
                  f"({format_cents(expense.amount_cents)})")

        elif args.command == "list":
            expenses = service.list_expenses()
            if not expenses:
                print("No expenses yet.")
            for expense in expenses:
                print(f"#{expense.id}  {expense.spent_on}  {expense.category.value:<7}  "
                      f"{format_cents(expense.amount_cents):>9}  {expense.description}")

        elif args.command == "total":
            print(f"Total spent: {format_cents(service.total_spent_cents())}")

        elif args.command == "delete":
            service.delete_expense(args.expense_id)
            print(f"Deleted expense #{args.expense_id}")

    except ExpenseTrackerError as error:          # one net for every app error
        print(f"Error: {error}")
        sys.exit(1)                               # non-zero exit code = "failed"


if __name__ == "__main__":
    main()