from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.connection import get_db
from models.models import User
from services.report_service import ReportService

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


@router.get("/dashboard")
def dashboard_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return ReportService.generate_dashboard_report(
        db,
        current_user.id,
        datetime.utcnow().year,
    )