from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict


class ProfileUpdate(BaseModel):
    current_balance: Decimal = Field(max_digits=12, decimal_places=2)
    balance_as_of: date


class ProfileResponse(BaseModel):
    id: int
    current_balance: Decimal
    balance_as_of: date
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)