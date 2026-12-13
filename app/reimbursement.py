from abc import ABC, abstractmethod


class ReimbursementPolicy(ABC):

    """A rule that decides how much of an expense gets paid back."""
    """Reimbursement Policy is a CONTRACT"""

    @abstractmethod
    def reimbursable_cents(self, amount_cents: int) -> int:
        """Return how many cents of amount_cents are reimbursed."""

# Each subclass is its own strategy


class FullReimbursement(ReimbursementPolicy):

    def reimbursable_cents(self, amount_cents: int) -> int:
        return amount_cents


"""
The config lives in the object. cap_cents and percent are passed in, not hard-coded.

Why ValueError and not your ValidationError? 
A bad cap or percent is a programmer or config mistake. 
It isn't bad user input, so it doesn't belong in the CLI's user-facing error path. 
"""


class CappedReimbursement(ReimbursementPolicy):

    def __init__(self, cap_cents: int) -> int:
        if cap_cents < 0:
            raise ValueError("cap_cents must be >= 0")
        self.cap_cents = cap_cents

    def reimbursable_cents(self, amount_cents: int) -> int:
        return min(amount_cents, self.cap_cents)


class PercentageReimbursement(ReimbursementPolicy):

    def __init__(self, percent: int):
        if not 0 <= percent <= 100:
            raise ValueError("percent must be between 0 and 100")
        self.percent = percent

    def reimbursable_cents(self, amount_cents):
        # Multiply first, then floor-divide, so we stay in whole cents
        return amount_cents * self.percent // 100
