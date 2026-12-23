
from decimal import Decimal
from pydantic import BaseModel, Field


class SimulatorRequest(BaseModel):
    principal: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    current_interest_rate: Decimal = Field(
        ge=0, max_digits=5, decimal_places=2
    )
    proposed_interest_rate: Decimal = Field(
        ge=0, max_digits=5, decimal_places=2
    )
    tenure_months: int = Field(gt=0, le=600)


class LoanCostResponse(BaseModel):
    monthly_emi: Decimal
    total_repayment: Decimal
    total_interest: Decimal


class SimulatorResponse(BaseModel):
    current_offer: LoanCostResponse
    proposed_offer: LoanCostResponse
    monthly_emi_difference: Decimal
    interest_savings: Decimal
