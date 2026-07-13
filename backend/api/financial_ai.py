from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.connection import get_db
from models.models import User

from services.financial_ai_service import FinancialAIService

router = APIRouter(
    prefix="/financial-ai",
    tags=["Financial AI"],
)


@router.get(
    "/summary",
)
def financial_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return FinancialAIService.get_financial_summary(
        db,
        current_user.id,
        datetime.utcnow().year,
    )