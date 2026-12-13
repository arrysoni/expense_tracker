"""
practice/lesson06_strategy.py: Strategy pattern practice notes

How to run (from the project root, prompt ends in `expense_tracker %`):
    python3 -m practice.lesson06_strategy
    - folder and file joined with a DOT, not a slash
    - no .py at the end
    - run from the root so Python can find app/ for the imports

The big idea:
    ReimbursementPolicy is the CONTRACT: "every policy has reimbursable_cents()".
    Each subclass is one STRATEGY: same method name, different math.
    Code that uses a policy only needs the contract, not the specific class.

Two separate moments to keep straight:
    1. Creating a policy -> pass its settings (cap, percent) to __init__
    2. Using a policy    -> pass the amount to reimbursable_cents()

Glossary:
    abc / ABC
        abc (lowercase) = built-in module, short for "Abstract Base Classes".
        ABC (uppercase) = a class inside that module.
        `from abc import ABC, abstractmethod` -> module on the left,
        things you want on the right (same shape as `from app.models import Category`).
        Inheriting from ABC switches on the checking: no objects until every
        @abstractmethod is filled in.

    Abstract method
        A method with a name and inputs but NO real code, marked with
        @abstractmethod. It means "every subclass MUST write this."
        Like a job description that lists a duty without doing it.

    Instantiation
        Creating an object from a class.
        class = blueprint (cookie cutter), instance = object made from it (cookie).
        CappedReimbursement(5000) instantiates -> food_policy is an instance.
        "Can't instantiate abstract class" = can't make an object from a contract.

    Abstract class
        A class that is only a contract (inherits ABC + has an @abstractmethod).
        You can't create objects from it directly.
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

# True -> its own class
print(isinstance(food_policy, CappedReimbursement))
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


# CappedReimbursement: $50.00
print(describe_payout(food_policy, 7000))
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
# Q6: an abstract class can't be instantiated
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


# ---------------------------------------------------------------
# Quiz Q2: a misspelled method name -> caught when instantiating
# ---------------------------------------------------------------
print("--- Typo: subclass misspells the required method ---")

# Think of the base class as a FORM with one REQUIRED field: reimbursable_cents.
# The typo writes the answer in a NEW, extra field with a different label.
# The required field is still blank -> the form is rejected on "submit".


# "reimburseable" instead of "reimbursable" -> just a new extra method
class TypoPolicy(ReimbursementPolicy):
    def reimburseable_cents(self, amount_cents: int) -> int:
        return amount_cents


# Step 1: writing the class -> NO error. Subclasses may add extra methods.
print("Step 1: class written, no error yet")

# Python keeps a note of required methods still not filled in
# Expected: frozenset({'reimbursable_cents'})
print("Still missing:", TypoPolicy.__abstractmethods__)

# Step 2: instantiating -> THIS is the checkpoint, so the error happens here
try:
    typo_policy = TypoPolicy()
except TypeError as error:
    print("Step 2: TypeError:", error)

# Fix: spell the method exactly like the parent's -> note is empty -> works.


# ---------------------------------------------------------------
# Compare: the SAME typo WITHOUT ABC -> silent wrong answer later
# ---------------------------------------------------------------
print("--- Same typo, no ABC ---")


class PlainPolicy:                      # no ABC, no @abstractmethod
    def reimbursable_cents(self, amount_cents: int) -> int:
        pass                            # does nothing -> returns None


class PlainTypoPolicy(PlainPolicy):
    def reimburseable_cents(self, amount_cents: int) -> int:
        return amount_cents


plain_typo_policy = PlainTypoPolicy()   # no error: object is created fine
# None -> the parent's empty method ran, so the reimbursement silently disappeared
print(plain_typo_policy.reimbursable_cents(7000))

# Note:
#   With ABC    -> error when the object is CREATED, message names the missing method
#   Without ABC -> no error, wrong value (None) shows up LATER, far from the typo
#
# Tech-screen line: "I used an abstract base class so a policy that forgets to
# implement reimbursable_cents fails the moment it's created, instead of
# returning a wrong amount later."

