from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import uuid
from datetime import datetime, date
from typing import Any, Dict, List, Optional
from models.models import Receipt
from repositories.receipt_repository import ReceiptRepository
from services.storage_service import StorageService
from services.ocr_service import OCRService
from services.ai_service import AIService
from utils.logger import logger

class ReceiptService:
    @staticmethod
    def _cleanup_saved_file(storage_service: StorageService, file_path: str) -> None:
        if not storage_service.delete_file(file_path):
            logger.warning(f"Unable to clean up receipt upload file: {file_path}")

    @staticmethod
    def process_receipt_upload(
        db: Session,
        user_id: uuid.UUID,
        filename: str,
        file_content: bytes,
        storage_service: StorageService,
        ocr_service: OCRService,
        ai_service: AIService
    ) -> Receipt:
        # 1. Save file to storage
        file_path = storage_service.save_file(file_content, filename, folder="receipts")
        
        try:
            # 2. Extract raw text with OCR
            ocr_text = ocr_service.extract_text(file_path)
            
            # 3. Extract structured data with AI
            ai_data = ai_service.extract_receipt(ocr_text)
            
            # 4. Normalize & Validate data
            receipt_data = ReceiptService._validate_and_normalize_receipt(ai_data)
            
            # 5. Save in database
            receipt = ReceiptRepository.create(
                db, 
                user_id, 
                receipt_data, 
                file_path
            )
            
            logger.info(f"Processed and saved receipt from merchant '{receipt.merchant_name}' successfully.")
            return receipt

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to process receipt: {e}", exc_info=True)
            ReceiptService._cleanup_saved_file(storage_service, file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process receipt file: {str(e)}"
            )

    @staticmethod
    def _parse_date(value: Optional[str], default: date) -> date:
        if not value:
            return default
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            logger.warning(f"Ignoring invalid receipt date value: {value}")
            return default

    @staticmethod
    def _parse_float(value: Any, default: float = 0.0) -> float:
        try:
            return float(value or default)
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _validate_and_normalize_receipt(ai_data: Dict[str, Any]) -> Dict[str, Any]:
        merchant_name = ai_data.get("merchant_name") or "Unknown Merchant"
        receipt_date = ReceiptService._parse_date(ai_data.get("date"), date.today())
        amount = ReceiptService._parse_float(ai_data.get("amount"))
        tax_amount = ReceiptService._parse_float(ai_data.get("tax_amount"))
            
        return {
            "merchant_name": merchant_name,
            "date": receipt_date,
            "amount": amount,
            "category": ai_data.get("category") or "Miscellaneous",
            "payment_method": ai_data.get("payment_method") or "cash",
            "tax_amount": tax_amount
        }

    @staticmethod
    def get_receipts(db: Session, user_id: uuid.UUID) -> List[Receipt]:
        return ReceiptRepository.get_all_by_user(db, user_id)

    @staticmethod
    def get_receipt(db: Session, receipt_id: uuid.UUID, user_id: uuid.UUID) -> Receipt:
        receipt = ReceiptRepository.get_by_id(db, receipt_id, user_id)
        if not receipt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Receipt not found."
            )
        return receipt

    @staticmethod
    def delete_receipt(db: Session, receipt_id: uuid.UUID, user_id: uuid.UUID, storage_service: StorageService) -> bool:
        receipt = ReceiptRepository.get_by_id(db, receipt_id, user_id)
        if not receipt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Receipt not found."
            )
        storage_service.delete_file(receipt.file_path)
        return ReceiptRepository.delete(db, receipt_id, user_id)
