from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.connection import get_db
from models.models import User
from services.financial_health_service import FinancialHealthService
from schemas.financial_health import FinancialHealthResponse

router = APIRouter(
    prefix="/financial-health",
    tags=["Financial Health"],
)


@router.get(
    "/",
    response_model=FinancialHealthResponse
)
def get_financial_health(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return FinancialHealthService.calculate_score(
        db,
        current_user.id,
    )