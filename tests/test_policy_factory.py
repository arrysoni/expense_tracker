from app.models import Category
from app.policy_factory import policy_for
from app.reimbursement import ReimbursementPolicy


def test_every_category_has_a_policy():
    # Looping over the enum means a NEW category without a registry line fails here
    for category in Category:
        assert isinstance(policy_for(category), ReimbursementPolicy)