
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class LoanCreate(BaseModel):
    lender_name: str = Field(min_length=1, max_length=150)
    principal_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    emi_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    interest_rate: Decimal = Field(ge=0, max_digits=5, decimal_places=2)
    due_day: int = Field(ge=1, le=31)
    next_due_date: date
    status: Literal["active", "closed"] = "active"


class LoanUpdate(BaseModel):
    lender_name: str = Field(min_length=1, max_length=150)
    principal_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    emi_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    interest_rate: Decimal = Field(ge=0, max_digits=5, decimal_places=2)
    due_day: int = Field(ge=1, le=31)
    next_due_date: date
    status: Literal["active", "closed"]


class LoanResponse(BaseModel):
    id: int
    lender_name: str
    principal_amount: Decimal
    emi_amount: Decimal
    interest_rate: Decimal
    due_day: int
    next_due_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)
