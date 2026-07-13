from abc import ABC, abstractmethod
import json
import os
import re
from typing import Dict, Any, List
from core.config import settings
from utils.logger import logger
from sarvamai import SarvamAI

class AIService(ABC):
    @abstractmethod
    def extract_invoice(self, text: str) -> Dict[str, Any]:
        """
        Parses raw text from an invoice and extracts structured fields in JSON format.
        """
        pass

    @abstractmethod
    def extract_receipt(self, text: str) -> Dict[str, Any]:
        """
        Parses raw text from a receipt and extracts structured fields in JSON format.
        """
        pass

    @abstractmethod
    def classify_transaction(self, description: str) -> Dict[str, Any]:
        """
        Classifies a bank transaction description into category, confidence, and reasoning.
        """
        pass

    @abstractmethod
    def chat_response(self, query: str, chat_history: List[Dict[str, str]], context: str) -> str:
        """
        Generates a conversational answer to a user's financial question based on context.
        """
        pass

    @abstractmethod
    def generate_financial_insights(self, analytics_summary: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates financial recommendations, executive summaries, and insights based on analytics.
        """
        pass

class MockAIService(AIService):
    def extract_invoice(self, text: str) -> Dict[str, Any]:
        logger.info("[MockAIService] Extracting invoice data using regex rules")
        
        # Default fallback dictionary
        result = {
            "vendor_name": "Unknown Vendor",
            "invoice_number": "INV-UNKNOWN",
            "invoice_date": "2026-01-01",
            "due_date": None,
            "currency": "INR",
            "gstin": None,
            "tax_amount": 0.0,
            "grand_total": 0.0,
            "items": []
        }
        
        # Regex heuristics on OCR text
        if "acme vendor" in text.lower():
            result["vendor_name"] = "ACME VENDOR LTD"
            result["invoice_number"] = "INV-2026-0042"
            result["invoice_date"] = "2026-06-10"
            result["due_date"] = "2026-07-10"
            result["currency"] = "INR"
            result["gstin"] = "29AAAAA1111A1Z1"
            result["tax_amount"] = 4500.00
            result["grand_total"] = 29500.00
            result["items"] = [
                {"description": "Premium SaaS Subscription", "quantity": 1, "unit_price": 10000.00, "total_price": 10000.00},
                {"description": "Professional Consulting", "quantity": 5, "unit_price": 3000.00, "total_price": 15000.00}
            ]
            return result

        # Basic generic regex parsing as fallback
        inv_no_match = re.search(r"invoice\s*(?:number|no|#)?[:.\s]*([A-Z0-9\-]+)", text, re.IGNORECASE)
        if inv_no_match:
            result["invoice_number"] = inv_no_match.group(1).strip()
            
        vendor_match = re.search(r"(?:ltd|limited|corp|co|inc|company)\b", text, re.IGNORECASE)
        if vendor_match:
            # simple vendor guess
            lines = [l.strip() for l in text.split("\n") if l.strip()]
            if lines:
                result["vendor_name"] = lines[0]
                
        total_match = re.search(r"(?:grand\s*)?total[:.\s]*([\d,]+(?:\.\d{2})?)", text, re.IGNORECASE)
        if total_match:
            try:
                result["grand_total"] = float(total_match.group(1).replace(",", ""))
            except ValueError:
                pass
                
        date_match = re.search(r"date[:.\s]*(\d{4}-\d{2}-\d{2})", text, re.IGNORECASE)
        if date_match:
            result["invoice_date"] = date_match.group(1)

        return result

    def extract_receipt(self, text: str) -> Dict[str, Any]:
        logger.info("[MockAIService] Extracting receipt data using rules")
        
        result = {
            "merchant_name": "Unknown Merchant",
            "date": "2026-01-01",
            "amount": 0.0,
            "category": "Miscellaneous",
            "payment_method": "Cash",
            "tax_amount": 0.0
        }
        
        if "starbucks" in text.lower():
            result["merchant_name"] = "STARBUCKS COFFEE"
            result["date"] = "2026-06-15"
            result["amount"] = 525.00
            result["category"] = "Food"
            result["payment_method"] = "UPI"
            result["tax_amount"] = 25.00
            return result
            
        # Basic generic fallback regex
        amount_match = re.search(r"(?:total|amount|sum)[:.\s]*([\d,]+(?:\.\d{2})?)", text, re.IGNORECASE)
        if amount_match:
            try:
                result["amount"] = float(amount_match.group(1).replace(",", ""))
            except ValueError:
                pass
                
        merchant_lines = [l.strip() for l in text.split("\n") if l.strip()]
        if merchant_lines:
            result["merchant_name"] = merchant_lines[0]
            
        return result

    def classify_transaction(self, description: str) -> Dict[str, Any]:
        desc_lower = description.lower()
        
        # Keyword-based categorization rules
        mapping = {
            "starbucks": ("Food", 0.95),
            "swiggy": ("Food", 0.98),
            "zomato": ("Food", 0.98),
            "uber": ("Travel", 0.95),
            "ola": ("Travel", 0.92),
            "rent": ("Rent", 0.99),
            "electricity": ("Utilities", 0.95),
            "power": ("Utilities", 0.90),
            "water": ("Utilities", 0.90),
            "amazon web services": ("Subscriptions", 0.97),
            "aws": ("Subscriptions", 0.95),
            "netflix": ("Entertainment", 0.99),
            "spotify": ("Entertainment", 0.99),
            "salary": ("Salary", 0.99),
            "dividend": ("Investment", 0.90),
            "stock": ("Investment", 0.85),
            "insurance": ("Insurance", 0.95),
            "lic": ("Insurance", 0.90),
            "hospital": ("Healthcare", 0.95),
            "pharmacy": ("Healthcare", 0.92),
        }
        
        for keyword, (category, conf) in mapping.items():
            if keyword in desc_lower:
                return {
                    "category": category,
                    "confidence": conf,
                    "reasoning": f"Matched keyword '{keyword}' in the transaction description.",
                }
                
        return {
            "category": "Miscellaneous",
            "confidence": 0.50,
            "reasoning": "No known keyword matched the transaction description.",
        }

    def chat_response(self, query: str, chat_history: List[Dict[str, str]], context: str) -> str:
        q_lower = query.lower()
        if "spend" in q_lower or "spent" in q_lower:
            return "Based on your records, your total monthly spend is 31,525.00 INR. The biggest expense category is Rent (25,000.00 INR), followed by Office Utilities (4,500.00 INR) and Food (1,050.00 INR)."
        elif "duplicate" in q_lower:
            return "No duplicate invoices detected for this statement period."
        elif "report" in q_lower:
            return "You can generate and download your monthly financial report from the /reports tab. The report includes spending breakdown, cash flow analysis, and your Financial Health Score."
        elif "savings" in q_lower:
            return "To save money: 1) Consider optimizing office electricity utility costs. 2) Limit subscriptions like Premium SaaS if consulting hours drop. 3) Maintain a budget limit of 2,000 INR for Food and Dining."
        else:
            return "I am FinanceFlow AI, your personal financial intelligence agent. I can help analyze your statements, detect duplicate invoices, categorize expenses, and answer questions. Please ask about your spending, reports, or vendor costs!"

    def generate_financial_insights(self, analytics_summary: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "executive_summary": "Overall financial activity shows stable cash flow with a high savings rate of 65%. Rent remains the major fixed expense.",
            "recommendations": [
                "Set a budget of 30,000 INR for Subscriptions next month.",
                "Review ACME VENDORS charges which increased by 15% from last period.",
                "Optimize office utility charges (electricity bills represent 8% of total spending)."
            ],
            "financial_health_score_rationale": "High health score driven by solid savings rate, low debt-to-income, and budget compliance.",
            "recurring_expenses_detected": [
                {"description": "RENT-MUMBAI-APARTMENTS", "amount": 25000.00, "frequency": "monthly"},
                {"description": "Premium SaaS Subscription", "amount": 10000.00, "frequency": "monthly"}
            ]
        }

class SarvamAIService(AIService):
    """
    Actual implementation of Sarvam AI API for LLM completions.
    """
    def __init__(self):
        self.api_key = settings.SARVAM_API_KEY

        if not self.api_key:
            raise ValueError("SARVAM_API_KEY is not configured.")

        self.client = SarvamAI(
            api_subscription_key=self.api_key
        )

    @staticmethod
    def _parse_json_response(
        raw_json: str,
        fallback: Dict[str, Any],
        context: str
    ) -> Dict[str, Any]:

        if not raw_json:
            return fallback

        try:
            raw_json = raw_json.strip()

            if raw_json.startswith("```"):
                raw_json = raw_json.split("\n", 1)[1]
                raw_json = raw_json.rsplit("```", 1)[0].strip()

            parsed = json.loads(raw_json)

            if isinstance(parsed, dict):
                return parsed

            logger.warning(
                f"Sarvam returned non-object JSON for {context}."
            )

        except Exception as e:
            logger.warning(
                f"JSON parse failed ({context}): {e}"
            )

        return fallback

    def _call_llm(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> str:

        if (
            not self.api_key
            or "mock" in self.api_key.lower()
        ):
            logger.info("Using MockAIService")
            return ""
        print("=" * 60)
        print("Using Sarvam AI")
        print("Model:", settings.SARVAM_MODEL)
        print("API Key:", self.api_key[:10] + "...")
        print("=" * 60)

        try:
            print("\n===== CALLING SARVAM API =====")

            response = self.client.chat.completions(
                model=settings.SARVAM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0
            )

            print("===== SARVAM RESPONSE =====")
            print(response)
            print("============================\n")

            return response.choices[0].message.content

        except Exception as e:
            print("SARVAM ERROR:", e)
            logger.exception("Sarvam API failed")
            return ""
       
    def extract_invoice(self, text: str) -> Dict[str, Any]:
        system_prompt = (
            "You are an expert financial AI data extractor. Extract details from the provided invoice text. "
            "Return raw JSON format matching this schema: "
            "{\n"
            "  \"vendor_name\": \"string\",\n"
            "  \"invoice_number\": \"string\",\n"
            "  \"invoice_date\": \"YYYY-MM-DD\",\n"
            "  \"due_date\": \"YYYY-MM-DD or null\",\n"
            "  \"currency\": \"string (e.g. INR, USD)\",\n"
            "  \"gstin\": \"string or null\",\n"
            "  \"tax_amount\": float,\n"
            "  \"grand_total\": float,\n"
            "  \"items\": [\n"
            "    {\"description\": \"string\", \"quantity\": int, \"unit_price\": float, \"total_price\": float}\n"
            "  ]\n"
            "}"
        )
        prompt = f"Invoice OCR text:\n```\n{text}\n```"
        
        raw_json = self._call_llm(
            system_prompt,
            prompt
        )
        fallback = MockAIService().extract_invoice(text)
        return self._parse_json_response(raw_json, fallback, "invoice extraction")

    def extract_receipt(self, text: str) -> Dict[str, Any]:
        system_prompt = (
            "You are a receipt parsing assistant. Extract values from the receipt text. "
            "Return JSON matching: "
            "{\n"
            "  \"merchant_name\": \"string\",\n"
            "  \"date\": \"YYYY-MM-DD\",\n"
            "  \"amount\": float,\n"
            "  \"category\": \"string (Food, Travel, Utilities, Subscriptions, Rent, Miscellaneous)\",\n"
            "  \"payment_method\": \"string (Cash, UPI, Credit Card, Debit Card, Net Banking)\",\n"
            "  \"tax_amount\": float\n"
            "}"
        )
        prompt = f"Receipt OCR text:\n```\n{text}\n```"
        
        raw_json = self._call_llm(
            system_prompt,
            prompt
        )
        fallback = MockAIService().extract_receipt(text)
        return self._parse_json_response(raw_json, fallback, "receipt extraction")

    def classify_transaction(self, description: str) -> Dict[str, Any]:
        # Fast rule fallback first. If mock returns confident answer, we can use it.
        # Otherwise, ask LLM.
        mock_result = MockAIService().classify_transaction(description)
        if mock_result["confidence"] > 0.8:
            return mock_result
            
        system_prompt = (
            "You are a personal finance assistant. Classify the transaction description into one of these categories: "
            "Food, Travel, Healthcare, Education, Shopping, Entertainment, Salary, Utilities, Bills, Insurance, "
            "Investment, Rent, Subscriptions, Miscellaneous. "
            "Return JSON format: {\"category\": \"string\", \"confidence\": float, \"reasoning\": \"string\"}"
        )
        prompt = f"Transaction description: {description}"
        raw_json = self._call_llm(
                system_prompt,
                prompt
            )
        return self._parse_json_response(raw_json, mock_result, "transaction classification")

    def chat_response(
        self,
        query: str,
        chat_history: List[Dict[str, str]],
        context: str
    ) -> str:

        if not self.api_key or "mock" in self.api_key.lower():
            return MockAIService().chat_response(query, chat_history, context)

        system_prompt = (
            "You are FinanceFlow AI, a helpful financial assistant.\n\n"
            f"Context:\n{context}"
        )

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        for msg in chat_history[-6:]:
            messages.append(
                {
                    "role": msg["role"],
                    "content": msg["content"]
                }
            )

        messages.append(
            {
                "role": "user",
                "content": query
            }
        )

        try:
            response = self.client.chat.completions(
                model="sarvam-30b",
                messages=messages,
                temperature=0.5
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Sarvam Chat Error: {e}")
            return MockAIService().chat_response(query, chat_history, context)

    def generate_financial_insights(
    self,
    analytics_summary: Dict[str, Any]
) -> Dict[str, Any]:

        system_prompt = (
            "You are a senior financial planner. "
            "Review the monthly financial summaries and generate strategic recommendations.\n"
            "Return JSON."
        )

        prompt = f"Analytics Data:\n```json\n{json.dumps(analytics_summary)}\n```"

        raw_json = self._call_llm(
            system_prompt,
            prompt
        )

        fallback = MockAIService().generate_financial_insights(
            analytics_summary
        )

        return self._parse_json_response(
            raw_json,
            fallback,
            "financial insights"
        )
# Dependency injection provider for AI Service
def get_ai_service() -> AIService:
    print("Creating AI Service")

    if os.getenv("USE_MOCK_AI", "false").lower() == "true":
        print("Using MockAIService")
        return MockAIService()

    print("Using SarvamAIService")
    return SarvamAIService()
