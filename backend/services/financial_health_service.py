import uuid
from sqlalchemy.orm import Session

from repositories.analytics_repository import AnalyticsRepository


class FinancialHealthService:

    @staticmethod
    def calculate_score(db: Session, user_id: uuid.UUID):

        dashboard = AnalyticsRepository.get_dashboard_summary(
            db,
            user_id
        )

        budget_usage = AnalyticsRepository.get_budget_usage(
            db,
            user_id
        )

        income = float(dashboard["total_income"])
        expense = float(dashboard["total_expense"])

        savings = max(0, income - expense)

        savings_rate = (savings / income) * 100 if income else 0

        budget_score = 100

        if budget_usage:

            usage = []

            for budget in budget_usage:

                limit = float(budget.limit_amount)

                spent = float(budget.spent_amount)

                if limit > 0:

                    usage.append((spent / limit) * 100)

            if usage:

                avg = sum(usage) / len(usage)

                budget_score = max(0, 100 - avg)

        score = (
            savings_rate * 0.60 +
            budget_score * 0.40
        )

        score = round(min(score, 100), 2)

        if score >= 85:
            status = "Excellent"
        elif score >= 70:
            status = "Good"
        elif score >= 50:
            status = "Average"
        else:
            status = "Poor"

        recommendations = []

        if savings_rate < 20:
            recommendations.append(
                "Increase monthly savings."
            )

        if budget_score < 70:
            recommendations.append(
                "Reduce spending in high-usage budget categories."
            )

        if not recommendations:
            recommendations.append(
                "Your financial health is excellent."
            )

        return {
            "score": score,
            "status": status,
            "income": income,
            "expense": expense,
            "savings": savings,
            "savings_rate": round(savings_rate, 2),
            "budget_score": round(budget_score, 2),
            "recommendations": recommendations,
        }