import uuid
from typing import List, Optional
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.models import BankStatement, Transaction


class TransactionRepository:
    """
    Repository for BankStatement and Transaction CRUD operations.
    Handles all database interactions for the bank statement processing module.
    """

    # ── BankStatement Operations ───────────────────────────────────────

    @staticmethod
    def create_bank_statement(
        db: Session,
        user_id: uuid.UUID,
        bank_name: str,
        file_path: str,
        period_start: Optional[date] = None,
        period_end: Optional[date] = None,
    ) -> BankStatement:
        db_statement = BankStatement(
            user_id=user_id,
            bank_name=bank_name,
            statement_period_start=period_start,
            statement_period_end=period_end,
            file_path=file_path,
        )
        db.add(db_statement)
        db.flush()  # Get ID without committing (caller manages transaction)
        return db_statement

    @staticmethod
    def update_statement_totals(
        db: Session,
        statement: BankStatement,
        total_transactions: int,
        total_debit: float,
        total_credit: float,
    ) -> BankStatement:
        statement.total_transactions = total_transactions
        statement.total_debit = total_debit
        statement.total_credit = total_credit
        db.flush()
        return statement

    @staticmethod
    def get_statements_by_user(db: Session, user_id: uuid.UUID) -> List[BankStatement]:
        return (
            db.query(BankStatement)
            .filter(BankStatement.user_id == user_id)
            .order_by(BankStatement.created_at.desc())
            .all()
        )

    @staticmethod
    def get_statement_by_id(
        db: Session, statement_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[BankStatement]:
        return (
            db.query(BankStatement)
            .filter(BankStatement.id == statement_id, BankStatement.user_id == user_id)
            .first()
        )

    @staticmethod
    def delete_statement(
        db: Session, statement_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        db_statement = (
            db.query(BankStatement)
            .filter(BankStatement.id == statement_id, BankStatement.user_id == user_id)
            .first()
        )
        if not db_statement:
            return False
        db.delete(db_statement)  # Cascade deletes linked transactions
        db.commit()
        return True

    # ── Transaction Operations ─────────────────────────────────────────

    @staticmethod
    def bulk_create_transactions(
        db: Session,
        user_id: uuid.UUID,
        bank_statement_id: uuid.UUID,
        transactions_data: List[dict],
    ) -> List[Transaction]:
        """
        Batch-insert parsed & categorized transactions linked to a bank statement.
        Each dict in transactions_data should contain keys matching Transaction columns.
        """
        db_transactions = []
        for txn in transactions_data:
            db_txn = Transaction(
                user_id=user_id,
                bank_statement_id=bank_statement_id,
                transaction_date=txn["transaction_date"],
                description=txn["description"],
                debit=txn.get("debit", 0.0),
                credit=txn.get("credit", 0.0),
                balance=txn.get("balance", 0.0),
                merchant_name=txn.get("merchant_name"),
                category=txn.get("category", "Miscellaneous"),
                category_confidence=txn.get("category_confidence"),
                source="bank_statement",
            )
            db.add(db_txn)
            db_transactions.append(db_txn)

        db.flush()
        return db_transactions

    @staticmethod
    def get_transactions_by_user(
        db: Session,
        user_id: uuid.UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        category: Optional[str] = None,
    ) -> List[Transaction]:
        query = db.query(Transaction).filter(Transaction.user_id == user_id)

        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.filter(Transaction.transaction_date <= end_date)
        if category:
            query = query.filter(Transaction.category.ilike(category))

        return query.order_by(Transaction.transaction_date.desc()).all()

    @staticmethod
    def get_transactions_by_statement(
        db: Session,
        statement_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> List[Transaction]:
        return (
            db.query(Transaction)
            .filter(
                Transaction.bank_statement_id == statement_id,
                Transaction.user_id == user_id,
            )
            .order_by(Transaction.transaction_date.asc())
            .all()
        )
