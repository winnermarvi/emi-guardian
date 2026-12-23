
from decimal import Decimal, ROUND_HALF_UP


CENT = Decimal("0.01")


def calculate_loan_cost(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
):
    principal = Decimal(str(principal))
    annual_interest_rate = Decimal(str(annual_interest_rate))

    if principal <= 0:
        raise ValueError("Principal must be greater than zero.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if tenure_months <= 0:
        raise ValueError("Tenure must be greater than zero.")

    monthly_rate = annual_interest_rate / Decimal("1200")

    if monthly_rate == 0:
        emi = principal / Decimal(tenure_months)
    else:
        factor = (1 + monthly_rate) ** tenure_months

        emi = (
            principal * monthly_rate * factor
            / (factor - 1)
        )

    emi = emi.quantize(CENT, rounding=ROUND_HALF_UP)

    total_repayment = emi * tenure_months
    total_interest = total_repayment - principal

    return {
        "monthly_emi": emi,
        "total_repayment": total_repayment.quantize(CENT),
        "total_interest": total_interest.quantize(CENT),
    }


def compare_loan_offers(
    principal: Decimal,
    current_interest_rate: Decimal,
    proposed_interest_rate: Decimal,
    tenure_months: int,
):
    current_offer = calculate_loan_cost(
        principal,
        current_interest_rate,
        tenure_months,
    )

    proposed_offer = calculate_loan_cost(
        principal,
        proposed_interest_rate,
        tenure_months,
    )

    interest_savings = (
        current_offer["total_interest"]
        - proposed_offer["total_interest"]
    )

    return {
        "current_offer": current_offer,
        "proposed_offer": proposed_offer,
        "monthly_emi_difference": (
            current_offer["monthly_emi"]
            - proposed_offer["monthly_emi"]
        ),
        "interest_savings": interest_savings,
    }
