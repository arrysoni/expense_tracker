class ExpenseTrackerError(Exception):
    """Base class for every error this app raises on purpose."""


class ValidationError(ExpenseTrackerError):
    """Input breaks a business rule (e.g. negative amount)."""


class NotFoundError(ExpenseTrackerError):
    """The requested record does not exist."""