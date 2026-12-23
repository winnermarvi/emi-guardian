
from decimal import Decimal

import pytest

from app.services.loan_calculator import (
    calculate_loan_cost,
    compare_loan_offers,
)


def test_calculate_loan_cost():
    result = calculate_loan_cost(
        Decimal("1000000"),
        Decimal("10"),
        120,
    )

    assert result["monthly_emi"] == Decimal("13215.07")
    assert result["total_interest"] > 0


def test_zero_interest_rate():
    result = calculate_loan_cost(
        Decimal("120000"),
        Decimal("0"),
        12,
    )

    assert result["monthly_emi"] == Decimal("10000.00")
    assert result["total_interest"] == Decimal("0.00")


def test_compare_loan_offers():
    result = compare_loan_offers(
        Decimal("1000000"),
        Decimal("12"),
        Decimal("10"),
        120,
    )

    assert result["interest_savings"] > 0
    assert result["proposed_offer"]["monthly_emi"] < (
        result["current_offer"]["monthly_emi"]
    )


@pytest.mark.parametrize(
    "principal, rate, tenure",
    [
        ("0", "10", 120),
        ("100000", "-1", 120),
        ("100000", "10", 0),
    ],
)
def test_invalid_loan_inputs(principal, rate, tenure):
    with pytest.raises(ValueError):
        calculate_loan_cost(
            Decimal(principal),
            Decimal(rate),
            tenure,
        )
