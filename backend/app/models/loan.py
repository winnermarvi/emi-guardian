
from sqlalchemy import (
    Column, Integer, String, ForeignKey, Date, Numeric,
    CheckConstraint
)
from sqlalchemy.orm import relationship

from app.database import Base


class Loan(Base):
    __tablename__ = "loans"

    __table_args__ = (
        CheckConstraint("principal_amount > 0", name="ck_loan_principal_positive"),
        CheckConstraint("emi_amount > 0", name="ck_loan_emi_positive"),
        CheckConstraint("interest_rate >= 0", name="ck_loan_interest_nonnegative"),
        CheckConstraint("due_day BETWEEN 1 AND 31", name="ck_loan_due_day"),
        CheckConstraint("status IN ('active', 'closed')", name="ck_loan_status"),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    lender_name = Column(String(150), nullable=False)

    principal_amount = Column(Numeric(12, 2), nullable=False)
    emi_amount = Column(Numeric(12, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=False)

    due_day = Column(Integer, nullable=False)
    next_due_date = Column(Date, nullable=False)

    status = Column(String(20), nullable=False, default="active")

    user = relationship("User", back_populates="loans")
