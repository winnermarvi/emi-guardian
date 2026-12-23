from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict


class RiskAnalysisResponse(BaseModel):
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    assessment_date: datetime
    projection_end_date: date
    projected_min_balance: Decimal
    risk_reasons: list[dict]
    recommendations: list[str]


class RiskHistoryResponse(BaseModel):
    id: int
    assessment_date: datetime
    projection_end_date: date
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    projected_min_balance: Decimal
    risk_reasons: list[dict]

    model_config = ConfigDict(from_attributes=True)