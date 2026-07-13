import uuid
from datetime import date, datetime, timedelta
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy.orm import Session
from fuzzywuzzy import fuzz
from Levenshtein import distance as levenshtein_distance

from models.models import Invoice
from repositories.invoice_repository import InvoiceRepository
from utils.logger import logger


class DuplicateDetectionService:
    """
    Advanced duplicate detection service using:
    - Exact matching on invoice number, vendor, amount, and date
    - Fuzzy matching on invoice number and vendor name (fuzzywuzzy + Levenshtein)
    - Weighted scoring algorithm
    """

    # Thresholds
    EXACT_MATCH_THRESHOLD = 1.0
    FUZZY_MATCH_THRESHOLD = 0.84
    DATE_TOLERANCE_DAYS = 7

    # Weights for scoring
    INVOICE_NUMBER_WEIGHT = 0.50
    VENDOR_WEIGHT = 0.25
    AMOUNT_WEIGHT = 0.15
    DATE_WEIGHT = 0.10

    @staticmethod
    def _normalize_text(value: Optional[str]) -> str:
        """Normalize text for comparison."""
        if not value:
            return ""
        return " ".join(str(value).strip().lower().split())

    @staticmethod
    def _calculate_similarity_score(first_value: Optional[str], second_value: Optional[str]) -> float:
        """
        Calculate similarity score between two strings using:
        - Fuzzy ratio (sequence matching)
        - Partial ratio (substring matching)
        - Levenshtein distance (edit distance)
        """
        first_text = DuplicateDetectionService._normalize_text(first_value)
        second_text = DuplicateDetectionService._normalize_text(second_value)

        if not first_text or not second_text:
            return 0.0

        if first_text == second_text:
            return 1.0

        ratio_score = fuzz.ratio(first_text, second_text) / 100.0
        partial_score = fuzz.partial_ratio(first_text, second_text) / 100.0
        levenshtein_score = 1.0 - (
            levenshtein_distance(first_text, second_text)
            / max(len(first_text), len(second_text), 1)
        )
        return max(ratio_score, partial_score, levenshtein_score)

    @staticmethod
    def _check_exact_match(
        existing_invoice: Invoice,
        invoice_number: str,
        vendor_name: Optional[str],
        grand_total: Optional[float],
    ) -> bool:
        """Check if invoices match exactly."""
        number_match = (
            DuplicateDetectionService._normalize_text(existing_invoice.invoice_number)
            == DuplicateDetectionService._normalize_text(invoice_number)
        )

        vendor_match = True
        if vendor_name and existing_invoice.vendor:
            vendor_match = (
                DuplicateDetectionService._normalize_text(existing_invoice.vendor.name)
                == DuplicateDetectionService._normalize_text(vendor_name)
            )

        amount_match = True
        if grand_total is not None:
            amount_match = existing_invoice.grand_total == grand_total

        return number_match and vendor_match and amount_match

    @staticmethod
    def _check_date_proximity(
        existing_invoice: Invoice,
        invoice_date: Optional[date],
        tolerance_days: int = DATE_TOLERANCE_DAYS,
    ) -> bool:
        """Check if invoice dates are within tolerance range."""
        if not invoice_date or not existing_invoice.invoice_date:
            return False
        date_diff = abs((existing_invoice.invoice_date - invoice_date).days)
        return date_diff <= tolerance_days

    @staticmethod
    def _calculate_weighted_score(
        invoice_number_score: float,
        vendor_score: float,
        amount_score: float,
        date_score: float,
    ) -> float:
        """Calculate weighted similarity score."""
        total_score = (
            (invoice_number_score * DuplicateDetectionService.INVOICE_NUMBER_WEIGHT)
            + (vendor_score * DuplicateDetectionService.VENDOR_WEIGHT)
            + (amount_score * DuplicateDetectionService.AMOUNT_WEIGHT)
            + (date_score * DuplicateDetectionService.DATE_WEIGHT)
        )
        return round(total_score, 2)

    @staticmethod
    def detect_duplicates(
        db: Session,
        user_id: uuid.UUID,
        invoice_number: str,
        vendor_name: Optional[str] = None,
        grand_total: Optional[float] = None,
        invoice_date: Optional[date] = None,
    ) -> Tuple[Optional[Invoice], float, Dict[str, Any]]:
        """
        Detect duplicate invoices using multi-criteria matching.

        Returns:
            Tuple of (duplicate_invoice, similarity_score, analysis_details)
        """
        if not invoice_number:
            return None, 0.0, {"error": "Invoice number is required"}

        existing_invoices = InvoiceRepository.get_all_by_user(db, user_id)

        best_match: Optional[Invoice] = None
        best_score = 0.0
        best_analysis: Dict[str, Any] = {}

        for existing_invoice in existing_invoices:
            # Check for exact match first (high confidence)
            if DuplicateDetectionService._check_exact_match(
                existing_invoice, invoice_number, vendor_name, grand_total
            ):
                logger.info(
                    f"Exact duplicate found: {invoice_number} from user {user_id}"
                )
                return existing_invoice, 1.0, {"match_type": "exact"}

            # Calculate component scores
            invoice_number_score = DuplicateDetectionService._calculate_similarity_score(
                invoice_number, existing_invoice.invoice_number
            )

            vendor_score = (
                DuplicateDetectionService._calculate_similarity_score(
                    vendor_name, existing_invoice.vendor.name if existing_invoice.vendor else None
                )
                if vendor_name
                else 0.0
            )

            # Amount match is binary
            amount_score = 1.0 if (grand_total and existing_invoice.grand_total == grand_total) else 0.0

            # Date proximity scoring
            date_score = 0.0
            if invoice_date and DuplicateDetectionService._check_date_proximity(
                existing_invoice, invoice_date
            ):
                date_score = 1.0
            elif invoice_date and existing_invoice.invoice_date:
                # Partial score if dates are close but not exact
                date_diff = abs((existing_invoice.invoice_date - invoice_date).days)
                date_score = max(0.0, 1.0 - (date_diff / (DuplicateDetectionService.DATE_TOLERANCE_DAYS * 2)))

            # Calculate weighted score
            combined_score = DuplicateDetectionService._calculate_weighted_score(
                invoice_number_score, vendor_score, amount_score, date_score
            )

            # Track best match
            if combined_score > best_score:
                best_score = combined_score
                best_match = existing_invoice
                best_analysis = {
                    "match_type": "fuzzy",
                    "invoice_number_similarity": round(invoice_number_score, 2),
                    "vendor_similarity": round(vendor_score, 2),
                    "amount_match": amount_score == 1.0,
                    "date_proximity": date_score > 0.0,
                    "matched_invoice_id": str(existing_invoice.id),
                    "matched_invoice_number": existing_invoice.invoice_number,
                    "matched_vendor": existing_invoice.vendor.name if existing_invoice.vendor else "Unknown",
                }

        # Determine if match is significant enough
        if best_match and best_score >= DuplicateDetectionService.FUZZY_MATCH_THRESHOLD:
            logger.info(
                f"Potential duplicate detected for {invoice_number} "
                f"(score: {best_score}) from user {user_id}"
            )
            return best_match, best_score, best_analysis

        return None, best_score, best_analysis

    @staticmethod
    def get_duplicate_candidates(
        db: Session,
        user_id: uuid.UUID,
        invoice_number: str,
        vendor_name: Optional[str] = None,
        grand_total: Optional[float] = None,
        invoice_date: Optional[date] = None,
        limit: int = 5,
    ) -> List[Tuple[Invoice, float]]:
        """
        Get list of potential duplicate candidates sorted by similarity score.

        Returns:
            List of (invoice, similarity_score) tuples
        """
        existing_invoices = InvoiceRepository.get_all_by_user(db, user_id)
        candidates: List[Tuple[Invoice, float]] = []

        for existing_invoice in existing_invoices:
            # Skip exact matches as they're handled separately
            if DuplicateDetectionService._check_exact_match(
                existing_invoice, invoice_number, vendor_name, grand_total
            ):
                continue

            invoice_number_score = DuplicateDetectionService._calculate_similarity_score(
                invoice_number, existing_invoice.invoice_number
            )

            vendor_score = (
                DuplicateDetectionService._calculate_similarity_score(
                    vendor_name, existing_invoice.vendor.name if existing_invoice.vendor else None
                )
                if vendor_name
                else 0.0
            )

            amount_score = 1.0 if (grand_total and existing_invoice.grand_total == grand_total) else 0.0

            date_score = 0.0
            if invoice_date and DuplicateDetectionService._check_date_proximity(
                existing_invoice, invoice_date
            ):
                date_score = 1.0

            combined_score = DuplicateDetectionService._calculate_weighted_score(
                invoice_number_score, vendor_score, amount_score, date_score
            )

            if combined_score > 0.0:
                candidates.append((existing_invoice, combined_score))

        # Sort by score descending and limit
        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates[:limit]