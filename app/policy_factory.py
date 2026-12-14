from app.models import Category
from app.reimbursement import (
    ReimbursementPolicy,
    FullReimbursement,
    CappedReimbursement,
    PercentageReimbursement,
)

# Registry: one line per category. Adding a category = adding one line.
POLICY_BY_CATEGORY: dict[Category, ReimbursementPolicy] = {
    Category.TRAVEL: FullReimbursement(),
    Category.FOOD: CappedReimbursement(5000),
    Category.OFFICE: PercentageReimbursement(80),
    Category.OTHER: PercentageReimbursement(0),     # assumption: "other" is not reimbursed
}

def policy_for(category: Category) -> ReimbursementPolicy:
    """Return the reimbursement policy for a category."""
    try:
        return POLICY_BY_CATEGORY[category]
    except KeyError:
        raise ValueError(f"No reimbursement policy for category: {category.value}") from None