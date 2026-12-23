
from sqlalchemy import (
    Column, Integer, String, ForeignKey, Date, DateTime, Numeric, JSON,
    CheckConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    __table_args__ = (
        CheckConstraint(
            "risk_level IN ('LOW', 'MEDIUM', 'HIGH')",
            name="ck_risk_level"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    assessment_date = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    projection_end_date = Column(Date, nullable=False)
    risk_level = Column(String(20), nullable=False)
    projected_min_balance = Column(Numeric(12, 2), nullable=False)
    risk_reasons = Column(JSON, nullable=False)

    user = relationship("User", back_populates="risk_assessments")
