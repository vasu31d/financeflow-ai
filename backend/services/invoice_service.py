from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from fuzzywuzzy import fuzz
from Levenshtein import distance as levenshtein_distance
import uuid
from datetime import datetime, date
from typing import Any, Dict, List, Optional, Tuple
from models.models import Invoice
from repositories.invoice_repository import InvoiceRepository
from services.storage_service import StorageService
from services.ocr_service import OCRService
from services.ai_service import AIService
from utils.logger import logger

class InvoiceService:
    @staticmethod
    def _cleanup_saved_file(storage_service: StorageService, file_path: str) -> None:
        if not storage_service.delete_file(file_path):
            logger.warning(f"Unable to clean up invoice upload file: {file_path}")

    @staticmethod
    def _normalize_text(value: Optional[str]) -> str:
        if not value:
            return ""
        return " ".join(str(value).strip().lower().split())

    @staticmethod
    def _calculate_similarity_score(first_value: Optional[str], second_value: Optional[str]) -> float:
        first_text = InvoiceService._normalize_text(first_value)
        second_text = InvoiceService._normalize_text(second_value)

        if not first_text or not second_text:
            return 0.0

        if first_text == second_text:
            return 1.0

        ratio_score = fuzz.ratio(first_text, second_text) / 100.0
        partial_score = fuzz.partial_ratio(first_text, second_text) / 100.0
        levenshtein_score = 1.0 - (levenshtein_distance(first_text, second_text) / max(len(first_text), len(second_text), 1))
        return max(ratio_score, partial_score, levenshtein_score)

    @staticmethod
    def detect_duplicate_invoice(
        db: Session,
        user_id: uuid.UUID,
        invoice_number: Optional[str],
        vendor_name: Optional[str] = None,
        grand_total: Optional[float] = None,
    ) -> Tuple[Optional[Invoice], float]:
        if not invoice_number:
            return None, 0.0

        exact_duplicate = InvoiceRepository.check_duplicate(
            db,
            user_id,
            invoice_number,
            None,
            grand_total or 0.0,
        )
        if exact_duplicate:
            return exact_duplicate, 1.0

        existing_invoices = InvoiceRepository.get_all_by_user(db, user_id)
        best_match: Optional[Invoice] = None
        best_score = 0.0

        for invoice in existing_invoices:
            number_score = InvoiceService._calculate_similarity_score(invoice_number, invoice.invoice_number)
            vendor_score = InvoiceService._calculate_similarity_score(vendor_name, invoice.vendor.name if invoice.vendor else None)

            total_score = 1.0 if grand_total is not None and invoice.grand_total == grand_total else 0.0
            combined_score = (number_score * 0.7) + (vendor_score * 0.2) + (total_score * 0.1)

            if combined_score > best_score:
                best_score = combined_score
                best_match = invoice

        if best_match and best_score >= 0.84:
            return best_match, round(best_score, 2)
        return None, round(best_score, 2)

    @staticmethod
    def process_invoice_upload(
        db: Session,
        user_id: uuid.UUID,
        filename: str,
        file_content: bytes,
        storage_service: StorageService,
        ocr_service: OCRService,
        ai_service: AIService
    ) -> Invoice:
        # 1. Save uploaded file to storage
        file_path = storage_service.save_file(file_content, filename, folder="invoices")
        
        try:
            # 2. Execute OCR on file
            ocr_text = ocr_service.extract_text(file_path)
            
            # 3. Extract details using AI
            ai_data = ai_service.extract_invoice(ocr_text)
            print(ai_data)
            logger.info(f"AI Extracted Invoice Data: {ai_data}")
            print(ai_data)
            
            # 4. Normalize & Validate data
            invoice_data = InvoiceService._validate_and_normalize_invoice(ai_data)
            
            # 5. Resolve Vendor (Find or Create)
            vendor_name = invoice_data["vendor_name"]
            vendor = InvoiceRepository.get_vendor_by_name(db, user_id, vendor_name)
            if not vendor:
                vendor = InvoiceRepository.create_vendor(db, user_id, vendor_name)
                logger.info(f"Created new vendor: {vendor_name}")
            
            # 6. Duplicate Detection
            duplicate, similarity_score = InvoiceService.detect_duplicate_invoice(
                db,
                user_id,
                invoice_data["invoice_number"],
                vendor_name,
                invoice_data["grand_total"],
            )
            if duplicate:
                InvoiceService._cleanup_saved_file(storage_service, file_path)
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=(
                        f"Duplicate invoice detected: invoice '{invoice_data['invoice_number']}' already exists "
                        f"in your account (similarity {similarity_score:.2f})."
                    )
                )
                
            # 7. Create invoice in DB
            invoice = InvoiceRepository.create_invoice(
                db, 
                user_id, 
                vendor.id,
                invoice_data, 
                file_path
            )
            
            logger.info(f"Processed and saved invoice {invoice.invoice_number} successfully.")
            return invoice
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to process invoice: {e}", exc_info=True)
            InvoiceService._cleanup_saved_file(storage_service, file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process invoice file: {str(e)}"
            )

    @staticmethod
    def _parse_date(value: Optional[str], default: Optional[date] = None) -> Optional[date]:
        if not value:
            return default
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            logger.warning(f"Ignoring invalid invoice date value: {value}")
            return default

    @staticmethod
    def _parse_float(value: Any, default: float = 0.0) -> float:
        try:
            return float(value or default)
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _validate_and_normalize_invoice(ai_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parses date strings and validates totals.
        """
        vendor_name = ai_data.get("vendor_name") or "Unknown Vendor"
        invoice_number = ai_data.get("invoice_number") or f"INV-GEN-{uuid.uuid4().hex[:6].upper()}"

        invoice_date_val = InvoiceService._parse_date(ai_data.get("invoice_date"), date.today())
        due_date_val = InvoiceService._parse_date(ai_data.get("due_date"))
        grand_total = InvoiceService._parse_float(ai_data.get("grand_total"))
        tax_amount = InvoiceService._parse_float(ai_data.get("tax_amount"))

        items: List[Dict[str, Any]] = []
        for item in ai_data.get("items", []):
            try:
                desc = item.get("description") or "Item Description"
                qty = int(item.get("quantity") or 1)
                unit_p = InvoiceService._parse_float(item.get("unit_price"))
                total_p = InvoiceService._parse_float(item.get("total_price"), qty * unit_p)
                
                items.append({
                    "description": desc,
                    "quantity": qty,
                    "unit_price": unit_p,
                    "total_price": total_p
                })
            except (ValueError, TypeError):
                logger.warning(f"Skipping invalid invoice item from AI output: {item}")
                continue
                
        return {
            "vendor_name": vendor_name,
            "invoice_number": invoice_number,
            "invoice_date": invoice_date_val,
            "due_date": due_date_val,
            "currency": ai_data.get("currency") or "INR",
            "gstin": ai_data.get("gstin"),
            "tax_amount": tax_amount,
            "grand_total": grand_total,
            "payment_status": ai_data.get("payment_status") or "unpaid",
            "items": items
        }

    @staticmethod
    def get_invoices(db: Session, user_id: uuid.UUID) -> List[Invoice]:
        return InvoiceRepository.get_all_by_user(db, user_id)

    @staticmethod
    def get_invoice(db: Session, invoice_id: uuid.UUID, user_id: uuid.UUID) -> Invoice:
        invoice = InvoiceRepository.get_by_id(db, invoice_id, user_id)
        if not invoice:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invoice not found."
            )
        return invoice

    @staticmethod
    def delete_invoice(db: Session, invoice_id: uuid.UUID, user_id: uuid.UUID, storage_service: StorageService) -> bool:
        invoice = InvoiceRepository.get_by_id(db, invoice_id, user_id)
        if not invoice:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invoice not found."
            )
        # Delete storage file
        storage_service.delete_file(invoice.file_path)
        # Delete DB record
        return InvoiceRepository.delete(db, invoice_id, user_id)
