from datetime import datetime

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.connection import get_db
from models.models import User

from services.report_service import ReportService
from services.pdf_report_service import PDFReportService

router = APIRouter(
    prefix="/pdf-reports",
    tags=["PDF Reports"],
)


@router.get("/dashboard")
def dashboard_pdf(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    report = ReportService.generate_dashboard_report(
        db,
        current_user.id,
        datetime.utcnow().year,
    )

    pdf = PDFReportService.generate_dashboard_pdf(report)

    return StreamingResponse(
        pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=finance_report.pdf"
        },
    )