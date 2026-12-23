from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class ExpenseCreate(BaseModel):
    description: str = Field(min_length=1, max_length=255)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    expense_date: date
    frequency: Literal["one_time", "weekly", "monthly"] = "one_time"


class ExpenseUpdate(BaseModel):
    description: str = Field(min_length=1, max_length=255)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    expense_date: date
    frequency: Literal["one_time", "weekly", "monthly"]


class ExpenseResponse(BaseModel):
    id: int
    description: str
    amount: Decimal
    expense_date: date
    frequency: str

    model_config = ConfigDict(from_attributes=True)