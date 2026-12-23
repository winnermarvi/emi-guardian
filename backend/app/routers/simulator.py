
from fastapi import APIRouter, Depends, HTTPException
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.simulator import SimulatorRequest, SimulatorResponse
from app.services.loan_calculator import compare_loan_offers

router = APIRouter(prefix="/simulator", tags=["Loan Simulator"])


@router.post("/calculate", response_model=SimulatorResponse)
def calculate_simulator(
    data: SimulatorRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        result = compare_loan_offers(
            principal=data.principal,
            current_interest_rate=data.current_interest_rate,
            proposed_interest_rate=data.proposed_interest_rate,
            tenure_months=data.tenure_months,
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
