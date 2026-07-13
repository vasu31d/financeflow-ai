import uuid
from datetime import date
from sqlalchemy.orm import Session

from services.analytics_service import AnalyticsService
from services.financial_health_service import FinancialHealthService


class ReportService:

    @staticmethod
    def generate_dashboard_report(
        db: Session,
        user_id: uuid.UUID,
        year: int,
    ):

        dashboard = AnalyticsService.get_dashboard(
            db,
            user_id,
        )

        monthly = AnalyticsService.get_monthly_spending(
            db,
            user_id,
            year,
        )

        categories = AnalyticsService.get_category_breakdown(
            db,
            user_id,
        )

        vendors = AnalyticsService.get_vendor_spending(
            db,
            user_id,
        )

        health = FinancialHealthService.calculate_score(
            db,
            user_id,
        )

        return {
            "generated_at": date.today(),
            "dashboard": dashboard,
            "monthly_spending": monthly,
            "category_breakdown": categories,
            "vendor_spending": vendors,
            "financial_health": health,
        }