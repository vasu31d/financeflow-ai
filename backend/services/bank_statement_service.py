import csv
import io
import re
import uuid
from datetime import datetime, date
from typing import Dict, Any, List, Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.models import BankStatement, Transaction
from repositories.transaction_repository import TransactionRepository
from services.storage_service import StorageService
from services.ocr_service import OCRService
from services.ai_service import AIService
from services.expense_categorization_service import ExpenseCategorizationService
from utils.logger import logger

RawTransactionRow = Dict[str, str]
NormalizedTransaction = Dict[str, Any]


class BankStatementService:
    """
    Orchestrates bank statement processing:
    Upload → Detect Format → Parse → Normalize → Categorize → Store
    """

    # ── Column header synonyms for flexible CSV mapping ────────────────
    DATE_HEADERS = {"date", "transaction date", "txn date", "value date", "posting date", "trans date"}
    DESC_HEADERS = {"description", "narration", "particulars", "details", "remarks", "transaction details"}
    DEBIT_HEADERS = {"debit", "withdrawal", "debit amount", "dr", "withdrawals", "debit(inr)"}
    CREDIT_HEADERS = {"credit", "deposit", "credit amount", "cr", "deposits", "credit(inr)"}
    BALANCE_HEADERS = {"balance", "closing balance", "running balance", "available balance", "bal"}

    @staticmethod
    def _cleanup_saved_file(storage_service: StorageService, file_path: str) -> None:
        if not storage_service.delete_file(file_path):
            logger.warning(f"Unable to clean up bank statement upload file: {file_path}")

    @staticmethod
    def process_statement_upload(
        db: Session,
        user_id: uuid.UUID,
        filename: str,
        file_content: bytes,
        storage_service: StorageService,
        ocr_service: OCRService,
        ai_service: AIService,
    ) -> BankStatement:
        """
        Full pipeline: save file → detect format → parse rows → categorize → persist.
        """
        # 1. Save uploaded file
        file_path = storage_service.save_file(file_content, filename, folder="bank_statements")

        try:
            # 2. Detect format and extract raw rows
            ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

            if ext == "csv":
                raw_text = file_content.decode("utf-8", errors="replace")
                raw_rows = BankStatementService._parse_csv(raw_text)
            elif ext == "pdf":
                ocr_text = ocr_service.extract_text(file_path)
                raw_rows = BankStatementService._parse_text_statement(ocr_text)
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unsupported bank statement format: .{ext}. Supported: CSV, PDF.",
            )

            if not raw_rows:
                BankStatementService._cleanup_saved_file(storage_service, file_path)
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Could not parse any transactions from the uploaded statement.",
                )

            # 3. Normalize each row
            normalized = [BankStatementService._normalize_transaction(row) for row in raw_rows]
            normalized = [t for t in normalized if t is not None]

            if not normalized:
                BankStatementService._cleanup_saved_file(storage_service, file_path)
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="All parsed rows failed validation. Check statement format.",
                )

            # 4. Auto-categorize each transaction
            categorized = BankStatementService._categorize_transactions(normalized, ai_service)

            # 5. Detect bank name and period from data
            bank_name = BankStatementService._detect_bank_name(raw_rows, file_content)
            period_start, period_end = BankStatementService._detect_period(categorized)

            # 6. Compute totals
            total_debit = sum(t["debit"] for t in categorized)
            total_credit = sum(t["credit"] for t in categorized)

            # 7. Persist: create statement record
            statement = TransactionRepository.create_bank_statement(
                db=db,
                user_id=user_id,
                bank_name=bank_name,
                file_path=file_path,
                period_start=period_start,
                period_end=period_end,
            )

            # 8. Persist: bulk insert transactions
            TransactionRepository.bulk_create_transactions(
                db=db,
                user_id=user_id,
                bank_statement_id=statement.id,
                transactions_data=categorized,
            )

            # 9. Update statement totals
            TransactionRepository.update_statement_totals(
                db=db,
                statement=statement,
                total_transactions=len(categorized),
                total_debit=total_debit,
                total_credit=total_credit,
            )

            db.commit()
            db.refresh(statement)

            logger.info(
                f"Bank statement processed: {len(categorized)} transactions from '{bank_name}' "
                f"(debit={total_debit:.2f}, credit={total_credit:.2f})"
            )
            return statement

        except HTTPException:
            db.rollback()
            BankStatementService._cleanup_saved_file(storage_service, file_path)
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to process bank statement: {e}", exc_info=True)
            BankStatementService._cleanup_saved_file(storage_service, file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process bank statement: {str(e)}",
            )

    # ── CSV Parsing ────────────────────────────────────────────────────

    @staticmethod
    def _parse_csv(text: str) -> List[RawTransactionRow]:
        """
        Parse CSV text with flexible header detection.
        Supports various bank CSV formats by mapping known header synonyms.
        """
        rows: List[RawTransactionRow] = []

        # Try to detect delimiter
        sniffer_sample = text[:2048]
        try:
            dialect = csv.Sniffer().sniff(sniffer_sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel  # fallback to standard comma-delimited

        reader = csv.reader(io.StringIO(text), dialect)
        all_rows = [row for row in reader if any(cell.strip() for cell in row)]

        if len(all_rows) < 2:
            return rows

        # Find the header row: first row containing a date-like header keyword
        header_idx = None
        for idx, row in enumerate(all_rows):
            lower_cells = [c.strip().lower() for c in row]
            if any(cell in BankStatementService.DATE_HEADERS for cell in lower_cells):
                header_idx = idx
                break

        if header_idx is None:
            # Fallback: assume first row is header
            header_idx = 0

        headers = [c.strip().lower() for c in all_rows[header_idx]]

        # Build column index mapping
        col_map = BankStatementService._build_column_map(headers)

        if "date" not in col_map:
            # Cannot parse without at least a date column
            logger.warning("CSV parsing: no recognizable date column found.")
            return rows

        # Parse data rows
        for row in all_rows[header_idx + 1:]:
            if len(row) <= max(col_map.values()):
                # Pad row if needed
                row = row + [""] * (max(col_map.values()) + 1 - len(row))

            parsed = {
                "date": row[col_map["date"]].strip() if "date" in col_map else "",
                "description": row[col_map["description"]].strip() if "description" in col_map else "",
                "debit": row[col_map["debit"]].strip() if "debit" in col_map else "",
                "credit": row[col_map["credit"]].strip() if "credit" in col_map else "",
                "balance": row[col_map["balance"]].strip() if "balance" in col_map else "",
            }

            # Skip empty or header-like rows
            if not parsed["date"] or parsed["date"].lower() in BankStatementService.DATE_HEADERS:
                continue

            rows.append(parsed)

        return rows

    @staticmethod
    def _build_column_map(headers: List[str]) -> Dict[str, int]:
        """Map standard field names to column indices using header synonyms."""
        col_map: Dict[str, int] = {}

        for idx, header in enumerate(headers):
            clean = header.strip().lower()
            if clean in BankStatementService.DATE_HEADERS and "date" not in col_map:
                col_map["date"] = idx
            elif clean in BankStatementService.DESC_HEADERS and "description" not in col_map:
                col_map["description"] = idx
            elif clean in BankStatementService.DEBIT_HEADERS and "debit" not in col_map:
                col_map["debit"] = idx
            elif clean in BankStatementService.CREDIT_HEADERS and "credit" not in col_map:
                col_map["credit"] = idx
            elif clean in BankStatementService.BALANCE_HEADERS and "balance" not in col_map:
                col_map["balance"] = idx

        return col_map

    # ── PDF / Text Statement Parsing ───────────────────────────────────

    @staticmethod
    def _parse_text_statement(text: str) -> List[RawTransactionRow]:
        """
        Parse OCR-extracted text from a PDF bank statement.
        Tries CSV-like comma-delimited format first, then falls back to line-by-line regex.
        """
        # Many OCR outputs of bank PDFs resemble CSV data
        if "," in text and any(h in text.lower() for h in ("date", "description", "debit", "credit", "balance")):
            csv_result = BankStatementService._parse_csv(text)
            if csv_result:
                return csv_result

        # Fallback: line-by-line regex for common statement formats
        rows: List[RawTransactionRow] = []
        date_pattern = re.compile(
            r"(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}|\d{2}-\d{2}-\d{4})"
        )
        amount_pattern = re.compile(r"[\d,]+\.?\d{0,2}")

        for line in text.strip().split("\n"):
            line = line.strip()
            if not line:
                continue

            date_match = date_pattern.search(line)
            if not date_match:
                continue

            # Extract amounts from the line (after the date)
            rest = line[date_match.end():].strip()

            # Try to split on comma if comma-separated
            parts = [p.strip() for p in rest.split(",")]
            if len(parts) >= 3:
                rows.append({
                    "date": date_match.group(1),
                    "description": parts[0],
                    "debit": parts[1] if len(parts) > 1 else "",
                    "credit": parts[2] if len(parts) > 2 else "",
                    "balance": parts[3] if len(parts) > 3 else "",
                })
            else:
                # Best effort: treat rest as description, find trailing amounts
                amounts = amount_pattern.findall(rest)
                desc_end = rest
                for amt in amounts:
                    desc_end = desc_end.replace(amt, "", 1)
                desc_clean = re.sub(r"[,\s]+$", "", desc_end).strip()

                rows.append({
                    "date": date_match.group(1),
                    "description": desc_clean or "Unknown",
                    "debit": amounts[0] if len(amounts) >= 1 else "",
                    "credit": amounts[1] if len(amounts) >= 2 else "",
                    "balance": amounts[2] if len(amounts) >= 3 else "",
                })

        return rows

    # ── Normalization ──────────────────────────────────────────────────

    @staticmethod
    def _normalize_transaction(raw: RawTransactionRow) -> Optional[NormalizedTransaction]:
        """
        Normalize a raw parsed row into typed values.
        Returns None if the row is un-parseable (e.g. bad date).
        """
        # Parse date (try multiple formats)
        txn_date = BankStatementService._parse_date(raw.get("date", ""))
        if txn_date is None:
            return None

        description = raw.get("description", "").strip() or "No Description"

        debit = BankStatementService._parse_amount(raw.get("debit", ""))
        credit = BankStatementService._parse_amount(raw.get("credit", ""))
        balance = BankStatementService._parse_amount(raw.get("balance", ""))

        # Extract merchant name from description
        merchant = BankStatementService._extract_merchant(description)

        return {
            "transaction_date": txn_date,
            "description": description,
            "debit": debit,
            "credit": credit,
            "balance": balance,
            "merchant_name": merchant,
        }

    @staticmethod
    def _parse_date(date_str: str) -> Optional[date]:
        """Try parsing a date string with multiple common formats."""
        date_str = date_str.strip()
        if not date_str:
            return None

        formats = [
            "%Y-%m-%d",      # 2026-06-15
            "%d/%m/%Y",      # 15/06/2026
            "%m/%d/%Y",      # 06/15/2026
            "%d-%m-%Y",      # 15-06-2026
            "%d %b %Y",      # 15 Jun 2026
            "%d-%b-%Y",      # 15-Jun-2026
            "%Y/%m/%d",      # 2026/06/15
        ]
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        return None

    @staticmethod
    def _parse_amount(amount_str: str) -> float:
        """Parse a monetary amount string, handling commas and currency symbols."""
        if not amount_str or not amount_str.strip():
            return 0.0
        # Remove currency symbols, spaces, and commas
        cleaned = re.sub(r"[₹$€£,\s]", "", amount_str.strip())
        if not cleaned or cleaned == "-":
            return 0.0
        try:
            return abs(float(cleaned))
        except ValueError:
            return 0.0

    @staticmethod
    def _extract_merchant(description: str) -> Optional[str]:
        """
        Extract a merchant name from transaction description.
        Common patterns: UPI-MERCHANTNAME, POS-MERCHANTNAME, ACH-MERCHANTNAME
        """
        # Pattern: PREFIX-MERCHANT-DETAILS → take MERCHANT
        prefixed = re.match(
            r"(?:UPI|POS|ACH|NEFT|IMPS|RTGS|ATM|CARD)[_\-\s]+(.+?)(?:[_\-\s]+(?:INV|REF|TXN|ID).*)?$",
            description,
            re.IGNORECASE,
        )
        if prefixed:
            merchant = prefixed.group(1).strip()
            # Clean trailing reference-like suffixes
            merchant = re.sub(r"[_\-\s]+(INV|REF|TXN|ID|PAYMENT).*$", "", merchant, flags=re.IGNORECASE)
            return merchant.strip() if merchant.strip() else None

        # If description looks like a proper name (no common banking keywords), use it directly
        if len(description) > 3 and not re.match(r"^(Opening|Closing|Interest|Balance)", description, re.IGNORECASE):
            return description.strip()

        return None

    # ── Auto-Categorization ────────────────────────────────────────────

    @staticmethod
    def _categorize_transactions(
        transactions: List[NormalizedTransaction], ai_service: AIService
    ) -> List[NormalizedTransaction]:
        """
        Categorize each transaction using the existing AIService.classify_transaction().
        """
        for txn in transactions:
            try:
                result = ExpenseCategorizationService.categorize(
                    description=txn["description"],
                    amount=txn.get("debit") or txn.get("credit"),
                    merchant_name=txn.get("merchant_name"),
                    ai_service=ai_service,
                )
                txn["category"] = result.get("category", "Miscellaneous")
                txn["category_confidence"] = result.get("confidence", 0.5)
            except Exception as e:
                logger.warning(f"Categorization failed for '{txn['description']}': {e}")
                txn["category"] = "Miscellaneous"
                txn["category_confidence"] = 0.0
        return transactions

    # ── Helpers ─────────────────────────────────────────────────────────

    @staticmethod
    def _detect_bank_name(raw_rows: List[RawTransactionRow], file_content: bytes) -> str:
        """Attempt to detect bank name from file content or descriptions."""
        try:
            text_sample = file_content.decode("utf-8", errors="replace")[:1024].upper()
        except Exception:
            text_sample = ""

        known_banks = [
            "STATE BANK OF INDIA", "SBI", "HDFC", "ICICI", "AXIS BANK",
            "KOTAK", "YES BANK", "PUNJAB NATIONAL", "BANK OF BARODA",
            "CANARA BANK", "UNION BANK", "IDBI", "FEDERAL BANK",
            "INDUSIND", "BANDHAN", "RBL BANK",
        ]
        for bank in known_banks:
            if bank in text_sample:
                return bank.title()

        return "Unknown Bank"

    @staticmethod
    def _detect_period(transactions: List[NormalizedTransaction]) -> Tuple[Optional[date], Optional[date]]:
        """Derive statement period from transaction date range."""
        dates = [t["transaction_date"] for t in transactions if t.get("transaction_date")]
        if not dates:
            return None, None
        return min(dates), max(dates)

    # ── Read Operations (delegates to repository) ──────────────────────

    @staticmethod
    def get_statements(db: Session, user_id: uuid.UUID) -> List[BankStatement]:
        return TransactionRepository.get_statements_by_user(db, user_id)

    @staticmethod
    def get_statement(db: Session, statement_id: uuid.UUID, user_id: uuid.UUID) -> BankStatement:
        statement = TransactionRepository.get_statement_by_id(db, statement_id, user_id)
        if not statement:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bank statement not found.",
            )
        return statement

    @staticmethod
    def get_statement_transactions(
        db: Session, statement_id: uuid.UUID, user_id: uuid.UUID
    ) -> List[Transaction]:
        # Verify statement exists and belongs to user
        statement = TransactionRepository.get_statement_by_id(db, statement_id, user_id)
        if not statement:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bank statement not found.",
            )
        return TransactionRepository.get_transactions_by_statement(db, statement_id, user_id)

    @staticmethod
    def delete_statement(
        db: Session, statement_id: uuid.UUID, user_id: uuid.UUID, storage_service: StorageService
    ) -> bool:
        statement = TransactionRepository.get_statement_by_id(db, statement_id, user_id)
        if not statement:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bank statement not found.",
            )
        storage_service.delete_file(statement.file_path)
        return TransactionRepository.delete_statement(db, statement_id, user_id)
