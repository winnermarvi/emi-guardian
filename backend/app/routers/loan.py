
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.loan import Loan
from app.models.user import User
from app.schemas.loan import LoanCreate, LoanUpdate, LoanResponse

router = APIRouter(
    prefix="/loans",
    tags=["Loans"],
)


@router.post(
    "/",
    response_model=LoanResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_loan(
    loan_data: LoanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = Loan(
        user_id=current_user.id,
        **loan_data.model_dump(),
    )

    db.add(loan)
    db.commit()
    db.refresh(loan)

    return loan


@router.get("/", response_model=list[LoanResponse])
def get_loans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Loan)
        .filter(Loan.user_id == current_user.id)
        .all()
    )


@router.put("/{loan_id}", response_model=LoanResponse)
def update_loan(
    loan_id: int,
    loan_data: LoanUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = (
        db.query(Loan)
        .filter(
            Loan.id == loan_id,
            Loan.user_id == current_user.id,
        )
        .first()
    )

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    for key, value in loan_data.model_dump().items():
        setattr(loan, key, value)

    db.commit()
    db.refresh(loan)

    return loan


@router.delete("/{loan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = (
        db.query(Loan)
        .filter(
            Loan.id == loan_id,
            Loan.user_id == current_user.id,
        )
        .first()
    )

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    db.delete(loan)
    db.commit()

    return None
