from dataclasses import dataclass
from typing import Any, Dict, Optional

from services.ai_service import AIService
from utils.logger import logger


@dataclass(frozen=True)
class CategoryRule:
    category: str
    confidence: float
    reasoning: str


class ExpenseCategorizationService:
    """
    Reusable expense categorization engine.

    Applies deterministic keyword rules first. If no strong rule matches, it asks
    the configured AI service and normalizes the response into a stable shape.
    """

    DEFAULT_CATEGORY = "Miscellaneous"
    DEFAULT_CONFIDENCE = 0.50
    AI_FALLBACK_THRESHOLD = 0.80

    RULES: Dict[str, CategoryRule] = {
        "starbucks": CategoryRule("Food", 0.95, "Matched food merchant keyword 'starbucks'."),
        "swiggy": CategoryRule("Food", 0.98, "Matched food delivery keyword 'swiggy'."),
        "zomato": CategoryRule("Food", 0.98, "Matched food delivery keyword 'zomato'."),
        "uber": CategoryRule("Travel", 0.95, "Matched travel keyword 'uber'."),
        "ola": CategoryRule("Travel", 0.92, "Matched travel keyword 'ola'."),
        "rent": CategoryRule("Rent", 0.99, "Matched recurring housing keyword 'rent'."),
        "electricity": CategoryRule("Utilities", 0.95, "Matched utilities keyword 'electricity'."),
        "power": CategoryRule("Utilities", 0.90, "Matched utilities keyword 'power'."),
        "water": CategoryRule("Utilities", 0.90, "Matched utilities keyword 'water'."),
        "amazon web services": CategoryRule("Subscriptions", 0.97, "Matched cloud subscription keyword 'amazon web services'."),
        "aws": CategoryRule("Subscriptions", 0.95, "Matched cloud subscription keyword 'aws'."),
        "netflix": CategoryRule("Entertainment", 0.99, "Matched entertainment keyword 'netflix'."),
        "spotify": CategoryRule("Entertainment", 0.99, "Matched entertainment keyword 'spotify'."),
        "salary": CategoryRule("Salary", 0.99, "Matched income keyword 'salary'."),
        "dividend": CategoryRule("Investment", 0.90, "Matched investment income keyword 'dividend'."),
        "stock": CategoryRule("Investment", 0.85, "Matched investment keyword 'stock'."),
        "insurance": CategoryRule("Insurance", 0.95, "Matched insurance keyword 'insurance'."),
        "lic": CategoryRule("Insurance", 0.90, "Matched insurance keyword 'lic'."),
        "hospital": CategoryRule("Healthcare", 0.95, "Matched healthcare keyword 'hospital'."),
        "pharmacy": CategoryRule("Healthcare", 0.92, "Matched healthcare keyword 'pharmacy'."),
    }

    @classmethod
    def categorize(
        cls,
        description: str,
        ai_service: AIService,
        amount: Optional[float] = None,
        merchant_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        normalized_description = (description or "").strip()
        if not normalized_description:
            return cls._default_result("No transaction description was provided.")

        rule_result = cls._categorize_by_rules(normalized_description, merchant_name)
        if rule_result:
            return rule_result

        ai_result = cls._categorize_with_ai(
            description=normalized_description,
            amount=amount,
            merchant_name=merchant_name,
            ai_service=ai_service,
        )
        if ai_result["confidence"] > cls.DEFAULT_CONFIDENCE or ai_result["category"] != cls.DEFAULT_CATEGORY:
            return ai_result

        return cls._default_result("No rule matched and AI fallback did not identify a stronger category.")

    @classmethod
    def _categorize_by_rules(
        cls,
        description: str,
        merchant_name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        searchable_text = f"{description} {merchant_name or ''}".lower()
        for keyword, rule in cls.RULES.items():
            if keyword in searchable_text:
                return {
                    "category": rule.category,
                    "confidence": rule.confidence,
                    "reasoning": rule.reasoning,
                }
        return None

    @classmethod
    def _categorize_with_ai(
        cls,
        description: str,
        amount: Optional[float],
        merchant_name: Optional[str],
        ai_service: AIService,
    ) -> Dict[str, Any]:
        ai_description = cls._build_ai_description(description, amount, merchant_name)
        try:
            result = ai_service.classify_transaction(ai_description)
        except Exception as exc:
            logger.warning(f"AI expense categorization failed for '{description}': {exc}")
            return cls._default_result("AI fallback failed; using default category.")

        return cls._normalize_ai_result(result)

    @staticmethod
    def _build_ai_description(
        description: str,
        amount: Optional[float],
        merchant_name: Optional[str],
    ) -> str:
        parts = [description]
        if merchant_name:
            parts.append(f"Merchant: {merchant_name}")
        if amount is not None:
            parts.append(f"Amount: {amount}")
        return " | ".join(parts)

    @classmethod
    def _normalize_ai_result(cls, result: Dict[str, Any]) -> Dict[str, Any]:
        category = result.get("category") or cls.DEFAULT_CATEGORY
        confidence = cls._normalize_confidence(result.get("confidence"))
        reasoning = result.get("reasoning") or "AI fallback classified the transaction from its description."
        return {
            "category": category,
            "confidence": confidence,
            "reasoning": reasoning,
        }

    @classmethod
    def _default_result(cls, reasoning: str) -> Dict[str, Any]:
        return {
            "category": cls.DEFAULT_CATEGORY,
            "confidence": cls.DEFAULT_CONFIDENCE,
            "reasoning": reasoning,
        }

    @classmethod
    def _normalize_confidence(cls, value: Any) -> float:
        try:
            confidence = float(value)
        except (TypeError, ValueError):
            return cls.DEFAULT_CONFIDENCE
        return max(0.0, min(confidence, 1.0))
