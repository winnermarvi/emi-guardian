from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.models.income import IncomeEntry
from app.schemas.income import IncomeCreate, IncomeUpdate, IncomeResponse

router = APIRouter(prefix="/income", tags=["Income Management"])


@router.post("/", response_model=IncomeResponse, status_code=status.HTTP_201_CREATED)
def create_income(
    income_data: IncomeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    income = IncomeEntry(
        **income_data.model_dump(),
        user_id=current_user.id
    )

    db.add(income)
    db.commit()
    db.refresh(income)

    return income


@router.get("/", response_model=list[IncomeResponse])
def get_incomes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(IncomeEntry).filter(
        IncomeEntry.user_id == current_user.id
    ).all()


@router.put("/{income_id}", response_model=IncomeResponse)
def update_income(
    income_id: int,
    income_data: IncomeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    income = db.query(IncomeEntry).filter(
        IncomeEntry.id == income_id,
        IncomeEntry.user_id == current_user.id
    ).first()

    if not income:
        raise HTTPException(status_code=404, detail="Income entry not found")

    for field, value in income_data.model_dump().items():
        setattr(income, field, value)

    db.commit()
    db.refresh(income)

    return income


@router.delete("/{income_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_income(
    income_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    income = db.query(IncomeEntry).filter(
        IncomeEntry.id == income_id,
        IncomeEntry.user_id == current_user.id
    ).first()

    if not income:
        raise HTTPException(status_code=404, detail="Income entry not found")

    db.delete(income)
    db.commit()