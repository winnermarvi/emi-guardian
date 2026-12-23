from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class IncomeCreate(BaseModel):
    source: str = Field(min_length=1, max_length=150)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    expected_date: date
    status: Literal["expected", "received", "cancelled"] = "expected"


class IncomeUpdate(BaseModel):
    source: str = Field(min_length=1, max_length=150)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    expected_date: date
    status: Literal["expected", "received", "cancelled"]


class IncomeResponse(BaseModel):
    id: int
    source: str
    amount: Decimal
    expected_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)