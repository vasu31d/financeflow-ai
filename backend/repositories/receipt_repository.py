import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from models.models import Receipt

class ReceiptRepository:
    @staticmethod
    def get_by_id(db: Session, receipt_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Receipt]:
        return db.query(Receipt).filter(Receipt.id == receipt_id, Receipt.user_id == user_id).first()

    @staticmethod
    def get_all_by_user(db: Session, user_id: uuid.UUID) -> List[Receipt]:
        return db.query(Receipt).filter(Receipt.user_id == user_id).order_by(Receipt.date.desc()).all()

    @staticmethod
    def create(db: Session, user_id: uuid.UUID, receipt_data: dict, file_path: str) -> Receipt:
        db_receipt = Receipt(
            user_id=user_id,
            merchant_name=receipt_data["merchant_name"],
            date=receipt_data["date"],
            amount=receipt_data["amount"],
            category=receipt_data["category"],
            payment_method=receipt_data["payment_method"],
            tax_amount=receipt_data.get("tax_amount", 0.0),
            file_path=file_path
        )
        db.add(db_receipt)
        db.commit()
        db.refresh(db_receipt)
        return db_receipt

    @staticmethod
    def delete(db: Session, receipt_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        db_receipt = db.query(Receipt).filter(Receipt.id == receipt_id, Receipt.user_id == user_id).first()
        if not db_receipt:
            return False
        db.delete(db_receipt)
        db.commit()
        return True
