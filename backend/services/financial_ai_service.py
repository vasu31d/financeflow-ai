import uuid
from sqlalchemy.orm import Session

from services.analytics_service import AnalyticsService
from services.financial_health_service import FinancialHealthService


class FinancialAIService:

    @staticmethod
    def get_financial_summary(
        db: Session,
        user_id: uuid.UUID,
        year: int,
    ):

        dashboard = AnalyticsService.get_dashboard(
            db,
            user_id,
        )

        health = FinancialHealthService.calculate_score(
            db,
            user_id,
        )

        insights = []

        if dashboard["cash_flow"] < 0:
            insights.append(
                "Your expenses are higher than your income."
            )

        if health["score"] >= 80:
            insights.append(
                "Your financial health is excellent."
            )
        elif health["score"] >= 60:
            insights.append(
                "Your finances are stable but can be improved."
            )
        else:
            insights.append(
                "You should reduce unnecessary expenses."
            )

        if dashboard["pending_invoices"] > 0:
            insights.append(
                f"You have {dashboard['pending_invoices']} unpaid invoices."
            )

        return {
            "dashboard": dashboard,
            "financial_health": health,
            "insights": insights,
        }
    