import pytest
from services.ai_service import get_ai_service, MockAIService, AIService

def test_ai_service_dependency():
    ai_service = get_ai_service()
    assert isinstance(ai_service, AIService)

def test_mock_ai_extract_invoice():
    service = MockOCRTextInvoice = "Invoice from ACME VENDOR LTD with total 29500.00"
    ai_service = MockAIService()
    result = ai_service.extract_invoice(MockOCRTextInvoice)
    
    assert result["vendor_name"] == "ACME VENDOR LTD"
    assert result["invoice_number"] == "INV-2026-0042"
    assert result["grand_total"] == 29500.00
    assert len(result["items"]) == 2

def test_mock_ai_extract_receipt():
    text = "Receipt from STARBUCKS COFFEE amount 525.00"
    ai_service = MockAIService()
    result = ai_service.extract_receipt(text)
    
    assert result["merchant_name"] == "STARBUCKS COFFEE"
    assert result["amount"] == 525.00
    assert result["category"] == "Food"

def test_mock_ai_classify_transaction():
    ai_service = MockAIService()
    
    r1 = ai_service.classify_transaction("SWIGGY DELIVERY CO Bangalore")
    assert r1["category"] == "Food"
    assert r1["confidence"] > 0.9
    
    r2 = ai_service.classify_transaction("UBER RIDE TAXI Hyderabad")
    assert r2["category"] == "Travel"
    
    r3 = ai_service.classify_transaction("RENT APARTMENT MUMBAI")
    assert r3["category"] == "Rent"
    
    r4 = ai_service.classify_transaction("UNKNOWN MERCHANT FEE")
    assert r4["category"] == "Miscellaneous"
    assert r4["confidence"] == 0.50

def test_mock_ai_chat_response():
    ai_service = MockAIService()
    response = ai_service.chat_response("How much did I spend?", [], "")
    assert "monthly spend is 31,525.00 INR" in response

def test_mock_ai_financial_insights():
    ai_service = MockAIService()
    insights = ai_service.generate_financial_insights({})
    assert "savings rate of 65%" in insights["executive_summary"]
    assert len(insights["recommendations"]) == 3
