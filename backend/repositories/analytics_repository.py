import uuid
from datetime import date
from sqlalchemy import func, extract
from sqlalchemy.orm import Session

from models.models import (
    Invoice,
    Receipt,
    Transaction,
    Vendor,
    Budget,
)


class AnalyticsRepository:
    """Repository layer for analytics queries."""

    @staticmethod
    def get_dashboard_summary(db: Session, user_id: uuid.UUID):
        return {
            "total_income": db.query(
                func.coalesce(func.sum(Transaction.credit), 0)
            ).filter(
                Transaction.user_id == user_id
            ).scalar(),

            "total_expense": db.query(
                func.coalesce(func.sum(Transaction.debit), 0)
            ).filter(
                Transaction.user_id == user_id
            ).scalar(),

            "pending_invoices": db.query(
                Invoice
            ).filter(
                Invoice.user_id == user_id,
                Invoice.payment_status == "unpaid"
            ).count(),

            "paid_invoices": db.query(
                Invoice
            ).filter(
                Invoice.user_id == user_id,
                Invoice.payment_status == "paid"
            ).count(),
        }

    @staticmethod
    def get_monthly_spending(
        db: Session,
        user_id: uuid.UUID,
        year: int
    ):
        return (
            db.query(
                extract("month", Transaction.transaction_date).label("month"),
                func.sum(Transaction.debit).label("amount")
            )
            .filter(
                Transaction.user_id == user_id,
                extract("year", Transaction.transaction_date) == year
            )
            .group_by("month")
            .order_by("month")
            .all()
        )

    @staticmethod
    def get_category_breakdown(
        db: Session,
        user_id: uuid.UUID
    ):
        return (
            db.query(
                Transaction.category,
                func.sum(Transaction.debit).label("amount")
            )
            .filter(
                Transaction.user_id == user_id
            )
            .group_by(Transaction.category)
            .order_by(func.sum(Transaction.debit).desc())
            .all()
        )

    @staticmethod
    def get_vendor_spending(
        db: Session,
        user_id: uuid.UUID
    ):
        return (
            db.query(
                Vendor.name,
                func.sum(Invoice.grand_total).label("amount")
            )
            .join(
                Invoice,
                Vendor.id == Invoice.vendor_id
            )
            .filter(
                Vendor.user_id == user_id
            )
            .group_by(Vendor.name)
            .order_by(func.sum(Invoice.grand_total).desc())
            .all()
        )

    @staticmethod
    def get_recent_transactions(
        db: Session,
        user_id: uuid.UUID,
        limit: int = 10
    ):
        return (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user_id
            )
            .order_by(
                Transaction.transaction_date.desc()
            )
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_cash_flow(
        db: Session,
        user_id: uuid.UUID
    ):
        income = db.query(
            func.coalesce(func.sum(Transaction.credit), 0)
        ).filter(
            Transaction.user_id == user_id
        ).scalar()

        expense = db.query(
            func.coalesce(func.sum(Transaction.debit), 0)
        ).filter(
            Transaction.user_id == user_id
        ).scalar()

        return {
            "income": float(income),
            "expense": float(expense),
            "cash_flow": float(income) - float(expense),
        }

    @staticmethod
    def get_budget_usage(
        db: Session,
        user_id: uuid.UUID
    ):
        return (
            db.query(Budget)
            .filter(
                Budget.user_id == user_id
            )
            .all()
        )

    @staticmethod
    def get_top_categories(
        db: Session,
        user_id: uuid.UUID,
        limit: int = 5
    ):
        return (
            db.query(
                Transaction.category,
                func.sum(Transaction.debit).label("amount")
            )
            .filter(
                Transaction.user_id == user_id
            )
            .group_by(Transaction.category)
            .order_by(func.sum(Transaction.debit).desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_top_vendors(
        db: Session,
        user_id: uuid.UUID,
        limit: int = 5
    ):
        return (
            db.query(
                Vendor.name,
                func.sum(Invoice.grand_total).label("amount")
            )
            .join(
                Invoice,
                Vendor.id == Invoice.vendor_id
            )
            .filter(
                Vendor.user_id == user_id
            )
            .group_by(Vendor.name)
            .order_by(func.sum(Invoice.grand_total).desc())
            .limit(limit)
            .all()
        )