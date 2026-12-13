"""
play.py: Strategy pattern practice (not committed, ignored by .gitignore)

The big idea:
    ReimbursementPolicy is the CONTRACT: "every policy has reimbursable_cents()".
    Each subclass is one STRATEGY: same method name, different math.
    Code that uses a policy only needs the contract, not the specific class.

Two separate moments to keep straight:
    1. Creating a policy -> pass its settings (cap, percent) to __init__
    2. Using a policy    -> pass the amount to reimbursable_cents()
"""

from app.reimbursement import (
    ReimbursementPolicy,
    FullReimbursement,
    CappedReimbursement,
    PercentageReimbursement,
)


# ---------------------------------------------------------------
# Q1 + Q2: CappedReimbursement uses min(amount, cap)
# ---------------------------------------------------------------
print("--- Q1/Q2: capped at $50 ---")

# created ONCE with its setting (the cap)
food_policy = CappedReimbursement(5000)

# 2450 -> under the cap, full amount back
print(food_policy.reimbursable_cents(2450))
# 5000 -> min(7000, 5000), cut down to the cap
print(food_policy.reimbursable_cents(7000))

# Note: the same policy object is reused for many amounts.
# The cap lives in the object; the amount is passed in each call.


# ---------------------------------------------------------------
# Q3: PercentageReimbursement multiplies FIRST, then floor-divides
# ---------------------------------------------------------------
print("--- Q3: 80% of 1999 cents ---")

office_policy = PercentageReimbursement(80)

# 1599 -> 1999 * 80 = 159920, // 100 = 1599
print(office_policy.reimbursable_cents(1999))

# Note: 1999 is CENTS ($19.99), not dollars. All money stays as whole
# numbers of cents, so no decimals or float rounding anywhere.


# ---------------------------------------------------------------
# Q4: Polymorphism: same method call, different behavior
# ---------------------------------------------------------------
print("--- Q4: three policies, same $100 expense ---")

all_policies = [
    FullReimbursement(),           # no settings needed
    CappedReimbursement(5000),     # setting: cap
    PercentageReimbursement(80),   # setting: percent
]

for policy in all_policies:
    # type(policy).__name__ gives the class name as a string
    # print with two arguments separates them with a SPACE
    print(type(policy).__name__, policy.reimbursable_cents(10000))

# Expected:
#   FullReimbursement 10000
#   CappedReimbursement 5000
#   PercentageReimbursement 8000
#
# Note: the loop never checks "which kind of policy is this?". It just calls
# reimbursable_cents() and each object does its own math. That is the
# if/elif chain disappearing.


# ---------------------------------------------------------------
# Q5: isinstance checks the class AND every parent class
# ---------------------------------------------------------------
print("--- Q5: is a CappedReimbursement a ReimbursementPolicy? ---")

print(isinstance(food_policy, CappedReimbursement))    # True -> its own class
# True -> parent class ("is a")
print(isinstance(food_policy, ReimbursementPolicy))
# False -> a sibling, not a parent
print(isinstance(food_policy, FullReimbursement))

# Note: same rule as exceptions: ValidationError "is a" ExpenseTrackerError,
# so `except ExpenseTrackerError` catches it.


# ---------------------------------------------------------------
# Bonus: why the contract matters: one function works with ANY policy
# ---------------------------------------------------------------
print("--- Bonus: one function, any policy ---")


def describe_payout(policy: ReimbursementPolicy, amount_cents: int) -> str:
    """Works for every current AND future policy, with no if/elif inside."""
    paid_cents = policy.reimbursable_cents(amount_cents)
    dollars, cents = divmod(paid_cents, 100)
    return f"{type(policy).__name__}: ${dollars}.{cents:02d}"


print(describe_payout(food_policy, 7000))      # CappedReimbursement: $50.00
# PercentageReimbursement: $15.99
print(describe_payout(office_policy, 1999))

# Note: the type hint says ReimbursementPolicy (the contract), not a
# specific class. Adding a new policy later needs zero changes here.


# ---------------------------------------------------------------
# Q7: multiply first vs divide first (same precedence, left to right)
# ---------------------------------------------------------------
print("--- Q7: order matters with // ---")

amount_cents = 1999
# 1599 -> 159920 // 100, rounds once at the end
print(amount_cents * 80 // 100)
# 1520 -> 19 * 80, the 99 cents were thrown away early
print(amount_cents // 100 * 80)

# Note: not a BODMAS problem. * and // have equal precedence and run left
# to right. The problem is that // drops the remainder, so do it LAST.


# ---------------------------------------------------------------
# Q6: an abstract class can't be created directly
# ---------------------------------------------------------------
print("--- Q6: try to create the abstract base class ---")

try:
    broken_policy = ReimbursementPolicy()
except TypeError as error:
    print("TypeError:", error)

# Expected (roughly):
#   TypeError: Can't instantiate abstract class ReimbursementPolicy
#   without an implementation for abstract method 'reimbursable_cents'
#
# Note: ABC + @abstractmethod make the base class a contract only.
# Python refuses to build it, so nobody can use a "policy" with no math.
# Without the try/except, this error would stop the program here.
