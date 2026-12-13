import pytest

from app.reimbursement import (
    ReimbursementPolicy,
    FullReimbursement,
    CappedReimbursement,
    PercentageReimbursement,
)


def test_full_reimbursement_returns_whole_amount():
    # Arrange
    policy = FullReimbursement()
    # Act
    result_cents = policy.reimbursable_cents(12345)
    # Assert
    assert result_cents == 12345

# @pytest.mark.parametrize: one test runs once per row of data.
@pytest.mark.parametrize(
    "amount_cents, expected_cents",
    [
        (2450, 2450),   # under the cap
        (5000, 5000),   # exactly at the cap (boundary)
        (7000, 5000),   # over the cap, cut down
    ],
)
def test_capped_reimbursement_never_exceeds_cap(amount_cents, expected_cents):
    policy = CappedReimbursement(5000)
    assert policy.reimbursable_cents(amount_cents) == expected_cents


@pytest.mark.parametrize(
    "percent, amount_cents, expected_cents",
    [
        (80, 10000, 8000),
        (80, 1999, 1599),     # rounds down to whole cents
        (0, 10000, 0),        # lowest allowed percent
        (100, 10000, 10000),  # highest allowed percent
    ],
)
def test_percentage_reimbursement_rounds_down(percent, amount_cents, expected_cents):
    policy = PercentageReimbursement(percent)
    assert policy.reimbursable_cents(amount_cents) == expected_cents


def test_capped_reimbursement_rejects_negative_cap():
    # pytest.raises(..., match=...): the test passes only if that error is raised and its message contains that text.
    with pytest.raises(ValueError, match="cap_cents"):
        CappedReimbursement(-1)


@pytest.mark.parametrize("bad_percent", [-1, 101])
def test_percentage_reimbursement_rejects_out_of_range_percent(bad_percent):
    with pytest.raises(ValueError, match="percent"):
        PercentageReimbursement(bad_percent)


def test_base_policy_cannot_be_created():
    with pytest.raises(TypeError):
        ReimbursementPolicy()