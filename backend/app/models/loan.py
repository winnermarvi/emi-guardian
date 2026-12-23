
from sqlalchemy import Column, Integer, String, ForeignKey, Date, Numeric
from sqlalchemy.orm import relationship

from app.database import Base


class Loan(Base):
    __tablename__ = "loans"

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

    status = Column(
        String(20),
        nullable=False,
        default="active"
    )

    user = relationship("User", back_populates="loans")
