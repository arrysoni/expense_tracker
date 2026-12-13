"""
Practice: which `except` catches which error?

Family tree (from app/exceptions.py):

    Exception                  <- built into Python
    └── ExpenseTrackerError    <- ours: any error our app raises on purpose
        ├── ValidationError    <- ours: input breaks a business rule
        └── NotFoundError      <- ours: record does not exist

Rule: `except X` catches X and anything BELOW X in the tree.
A net catches downward, never sideways or upward.

Test sentence:
    "Is a [raised error] a kind of [error in the except]?"
    yes -> caught, no -> crash

Uncaught errors stop the program on that line; nothing after it runs.
"""

from app.exceptions import ExpenseTrackerError, NotFoundError, ValidationError


def run_test(label, error_to_raise, error_type_to_catch):
    """Raise one error and report whether the given except catches it."""
    try:
        try:
            raise error_to_raise
        except error_type_to_catch as error:
            print(f"{label}: caught      -> {type(error).__name__}: {error}")
    except Exception as error:
        # Only reached if the inner except missed it.
        # In a real program this would have crashed the script.
        print(f"{label}: NOT caught  -> {type(error).__name__} would crash the program")


# A: NotFoundError is a kind of ExpenseTrackerError -> caught (child of the net)
run_test("A", NotFoundError("No expense with id 7"), ExpenseTrackerError)

# B: NotFoundError is NOT a kind of ValidationError -> not caught (siblings)
run_test("B", NotFoundError("No expense with id 8"), ValidationError)

# C: ValidationError is a kind of ExpenseTrackerError -> caught (child of the net)
run_test("C", ValidationError("bad amount"), ExpenseTrackerError)

# D: ValidationError is NOT a kind of NotFoundError -> not caught (siblings)
run_test("D", ValidationError("bad amount"), NotFoundError)

# E: ValueError is NOT in our tree -> not caught (built-in, outside our family)
run_test("E", ValueError("oops"), ExpenseTrackerError)

# F: NotFoundError is a NotFoundError -> caught (exact match)
run_test("F", NotFoundError("No expense with id 9"), NotFoundError)

# G: ExpenseTrackerError is NOT a kind of ValidationError -> not caught (parent, net is below it)
run_test("G", ExpenseTrackerError("general app error"), ValidationError)

print("End of file")  # prints now, because run_test never lets an error escape