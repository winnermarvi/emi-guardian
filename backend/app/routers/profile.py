from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.models.financial_profile import FinancialProfile
from app.schemas.profile import ProfileUpdate, ProfileResponse

router = APIRouter(prefix="/profile", tags=["Financial Profile"])


@router.get("/", response_model=ProfileResponse)
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    profile = db.query(FinancialProfile).filter(
        FinancialProfile.user_id == current_user.id
    ).first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Financial profile not found"
        )

    return profile


@router.put("/", response_model=ProfileResponse)
def update_profile(
    profile_data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    profile = db.query(FinancialProfile).filter(
        FinancialProfile.user_id == current_user.id
    ).first()

    if not profile:
        profile = FinancialProfile(
            user_id=current_user.id,
            current_balance=profile_data.current_balance,
            balance_as_of=profile_data.balance_as_of
        )
        db.add(profile)
    else:
        profile.current_balance = profile_data.current_balance
        profile.balance_as_of = profile_data.balance_as_of

    db.commit()
    db.refresh(profile)

    return profile