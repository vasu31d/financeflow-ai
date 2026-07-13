import uuid
from sqlalchemy.orm import Session

from repositories.analytics_repository import AnalyticsRepository


class AnalyticsService:
    """Business logic for analytics."""

    @staticmethod
    def get_dashboard(db: Session, user_id: uuid.UUID):
        summary = AnalyticsRepository.get_dashboard_summary(db, user_id)
        cashflow = AnalyticsRepository.get_cash_flow(db, user_id)

        return {
            "total_income": float(summary["total_income"]),
            "total_expense": float(summary["total_expense"]),
            "cash_flow": float(cashflow["cash_flow"]),
            "pending_invoices": summary["pending_invoices"],
            "paid_invoices": summary["paid_invoices"],
        }

    @staticmethod
    def get_monthly_spending(
        db: Session,
        user_id: uuid.UUID,
        year: int
    ):
        records = AnalyticsRepository.get_monthly_spending(
            db,
            user_id,
            year
        )

        return [
            {
                "month": int(record.month),
                "amount": float(record.amount or 0)
            }
            for record in records
        ]

    @staticmethod
    def get_category_breakdown(
        db: Session,
        user_id: uuid.UUID
    ):
        categories = AnalyticsRepository.get_category_breakdown(
            db,
            user_id
        )

        total = sum(float(item.amount or 0) for item in categories)

        results = []

        for item in categories:
            amount = float(item.amount or 0)

            results.append({
                "category": item.category,
                "amount": amount,
                "percentage": round(
                    (amount / total) * 100,
                    2
                ) if total else 0
            })

        return results

    @staticmethod
    def get_vendor_spending(
        db: Session,
        user_id: uuid.UUID
    ):
        vendors = AnalyticsRepository.get_vendor_spending(
            db,
            user_id
        )

        return [
            {
                "vendor": item.name,
                "amount": float(item.amount or 0)
            }
            for item in vendors
        ]

    @staticmethod
    def get_cashflow(
        db: Session,
        user_id: uuid.UUID
    ):
        return AnalyticsRepository.get_cash_flow(
            db,
            user_id
        )

    @staticmethod
    def get_budget_usage(
        db: Session,
        user_id: uuid.UUID
    ):
        budgets = AnalyticsRepository.get_budget_usage(
            db,
            user_id
        )

        result = []

        for budget in budgets:

            spent = float(budget.spent_amount)
            limit = float(budget.limit_amount)

            result.append({
                "category": budget.category,
                "limit": limit,
                "spent": spent,
                "remaining": limit - spent,
                "usage_percent": round(
                    (spent / limit) * 100,
                    2
                ) if limit else 0
            })

        return result

    @staticmethod
    def get_top_categories(
        db: Session,
        user_id: uuid.UUID
    ):
        categories = AnalyticsRepository.get_top_categories(
            db,
            user_id
        )

        return [
            {
                "category": item.category,
                "amount": float(item.amount or 0)
            }
            for item in categories
        ]

    @staticmethod
    def get_top_vendors(
        db: Session,
        user_id: uuid.UUID
    ):
        vendors = AnalyticsRepository.get_top_vendors(
            db,
            user_id
        )

        return [
            {
                "vendor": item.name,
                "amount": float(item.amount or 0)
            }
            for item in vendors
        ]

    @staticmethod
    def get_recent_transactions(
        db: Session,
        user_id: uuid.UUID
    ):
        transactions = AnalyticsRepository.get_recent_transactions(
            db,
            user_id
        )

        return [
            {
                "date": transaction.transaction_date,
                "description": transaction.description,
                "merchant": transaction.merchant_name,
                "category": transaction.category,
                "debit": float(transaction.debit),
                "credit": float(transaction.credit),
                "balance": float(transaction.balance)
            }
            for transaction in transactions
        ]