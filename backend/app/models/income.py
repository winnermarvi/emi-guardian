
from sqlalchemy import (
    Column, Integer, String, ForeignKey, Date, Numeric,
    CheckConstraint
)
from sqlalchemy.orm import relationship

from app.database import Base


class IncomeEntry(Base):
    __tablename__ = "income_entries"

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_income_amount_positive"),
        CheckConstraint(
            "status IN ('expected', 'received', 'cancelled')",
            name="ck_income_status"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    source = Column(String(150), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    expected_date = Column(Date, nullable=False)

    status = Column(String(20), nullable=False, default="expected")

    user = relationship("User", back_populates="incomes")
