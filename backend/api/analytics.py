import uuid
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.connection import get_db
from models.models import User
from services.analytics_service import AnalyticsService

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    year = datetime.utcnow().year

    return {
        "summary": AnalyticsService.get_dashboard(
            db,
            current_user.id
        ),
        "monthly_spending": AnalyticsService.get_monthly_spending(
            db,
            current_user.id,
            year
        ),
        "category_breakdown": AnalyticsService.get_category_breakdown(
            db,
            current_user.id
        ),
        "vendor_spending": AnalyticsService.get_vendor_spending(
            db,
            current_user.id
        ),
        "cash_flow": AnalyticsService.get_cashflow(
            db,
            current_user.id
        ),
        "budget_usage": AnalyticsService.get_budget_usage(
            db,
            current_user.id
        ),
        "recent_transactions": AnalyticsService.get_recent_transactions(
            db,
            current_user.id
        ),
    }


@router.get("/monthly-spending")
def monthly_spending(
    year: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AnalyticsService.get_monthly_spending(
        db,
        current_user.id,
        year
    )


@router.get("/category-breakdown")
def category_breakdown(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AnalyticsService.get_category_breakdown(
        db,
        current_user.id
    )


@router.get("/vendor-spending")
def vendor_spending(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AnalyticsService.get_vendor_spending(
        db,
        current_user.id
    )


@router.get("/cashflow")
def cashflow(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AnalyticsService.get_cashflow(
        db,
        current_user.id
    )


@router.get("/budget-usage")
def budget_usage(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AnalyticsService.get_budget_usage(
        db,
        current_user.id
    )


@router.get("/top-categories")
def top_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AnalyticsService.get_top_categories(
        db,
        current_user.id
    )


@router.get("/top-vendors")
def top_vendors(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AnalyticsService.get_top_vendors(
        db,
        current_user.id
    )


@router.get("/recent-transactions")
def recent_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AnalyticsService.get_recent_transactions(
        db,
        current_user.id
    )