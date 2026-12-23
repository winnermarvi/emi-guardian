from datetime import timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.models.financial_profile import FinancialProfile
from app.models.income import IncomeEntry
from app.models.expense import ExpenseEntry
from app.models.loan import Loan
from app.models.risk_assessment import RiskAssessment
from app.schemas.risk import RiskAnalysisResponse, RiskHistoryResponse
from app.services.risk_engine import analyze_cashflow, generate_cashflow_events



router = APIRouter(prefix="/risk", tags=["Risk Analysis"])


@router.post("/analyze", response_model=RiskAnalysisResponse)
def analyze_risk(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = db.query(FinancialProfile).filter(
        FinancialProfile.user_id == current_user.id
    ).first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Financial profile not found. Set up your profile first.",
        )

    incomes = db.query(IncomeEntry).filter(
        IncomeEntry.user_id == current_user.id
    ).all()

    expenses = db.query(ExpenseEntry).filter(
        ExpenseEntry.user_id == current_user.id
    ).all()

    loans = db.query(Loan).filter(
        Loan.user_id == current_user.id,
        Loan.status == "active",
    ).all()

    projection_days = 30

    events = generate_cashflow_events(
        incomes=incomes,
        expenses=expenses,
        loans=loans,
        start_date=profile.balance_as_of,
        projection_days=30,
    )

    print("DEBUG EVENTS:", events)

    result = analyze_cashflow(
        current_balance=Decimal(str(profile.current_balance)),
        balance_as_of=profile.balance_as_of,
        incomes=incomes,
        expenses=expenses,
        loans=loans,
        projection_days=projection_days,
        safety_buffer=Decimal("5000.00"),
    )

    projection_end_date = profile.balance_as_of + timedelta(
        days=projection_days
    )

    assessment = RiskAssessment(
        user_id=current_user.id,
        projection_end_date=projection_end_date,
        risk_level=result["risk_level"],
        projected_min_balance=result["projected_min_balance"],
        risk_reasons=[
            {
                **reason,
                "amount": float(reason["amount"]),
                "projected_balance": float(reason["projected_balance"]),
                "shortfall": float(reason["shortfall"]),
            }
            for reason in result["risk_reasons"]
        ],
    )

    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    return {
        "risk_level": assessment.risk_level,
        "assessment_date": assessment.assessment_date,
        "projection_end_date": assessment.projection_end_date,
        "projected_min_balance": assessment.projected_min_balance,
        "risk_reasons": assessment.risk_reasons,
        "recommendations": result["recommendations"],
    }



@router.get("/history", response_model=list[RiskHistoryResponse])
def get_risk_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assessments = (
        db.query(RiskAssessment)
        .filter(RiskAssessment.user_id == current_user.id)
        .order_by(RiskAssessment.assessment_date.desc())
        .all()
    )

    return assessments