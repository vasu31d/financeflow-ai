from fastapi import APIRouter, Depends

from api.deps import get_current_user
from models.models import User
from schemas.schemas import ExpenseCategorizationRequest, ExpenseCategorizationResponse
from services.ai_service import AIService, get_ai_service
from services.expense_categorization_service import ExpenseCategorizationService


router = APIRouter(prefix="/expense-categorization", tags=["Expense Categorization"])


@router.post("/categorize", response_model=ExpenseCategorizationResponse)
def categorize_expense(
    payload: ExpenseCategorizationRequest,
    current_user: User = Depends(get_current_user),
    ai: AIService = Depends(get_ai_service),
):
    """
    Categorize an expense description using deterministic rules with AI fallback.
    """
    return ExpenseCategorizationService.categorize(
        description=payload.description,
        amount=payload.amount,
        merchant_name=payload.merchant_name,
        ai_service=ai,
    )
