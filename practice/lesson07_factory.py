from app.models import Category
from app.policy_factory import policy_for

print(policy_for(Category.FOOD).reimbursable_cents(7000))         # Q1
print(type(policy_for(Category("office"))).__name__)              # Q2
print(policy_for(Category.OTHER).reimbursable_cents(10000))       # Q3
print(policy_for(Category.TRAVEL) is policy_for(Category.TRAVEL)) # Q4