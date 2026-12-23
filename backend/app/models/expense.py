
from sqlalchemy import (
    Column, Integer, String, ForeignKey, Date, Numeric,
    CheckConstraint
)
from sqlalchemy.orm import relationship

from app.database import Base


class ExpenseEntry(Base):
    __tablename__ = "expense_entries"

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_expense_amount_positive"),
        CheckConstraint(
            "frequency IN ('one_time', 'weekly', 'monthly')",
            name="ck_expense_frequency"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    description = Column(String(255), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    expense_date = Column(Date, nullable=False)

    frequency = Column(String(20), nullable=False, default="one_time")

    user = relationship("User", back_populates="expenses")
