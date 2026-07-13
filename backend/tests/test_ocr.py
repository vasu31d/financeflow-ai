import pytest
from services.ocr_service import get_ocr_service, MockOCRService, OCRService

def test_ocr_service_dependency():
    ocr_service = get_ocr_service()
    assert isinstance(ocr_service, OCRService)

def test_mock_ocr_invoice():
    service = MockOCRService()
    text = service.extract_text("dummy_invoice.pdf")
    assert "INVOICE" in text
    assert "ACME VENDOR" in text
    assert "INV-2026-0042" in text

def test_mock_ocr_receipt():
    service = MockOCRService()
    text = service.extract_text("my_starbucks_receipt.png")
    assert "STARBUCKS" in text
    assert "UPI / Credit Card" in text
    assert "525.00" in text

def test_mock_ocr_statement():
    service = MockOCRService()
    text = service.extract_text("bank_statement_june.csv")
    assert "STATE BANK OF INDIA" in text
    assert "Opening Balance" in text
    assert "RENT-MUMBAI-APARTMENTS" in text
