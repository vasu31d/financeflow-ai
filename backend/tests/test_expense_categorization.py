from services.ai_service import MockAIService
from services.expense_categorization_service import ExpenseCategorizationService


class FallbackAIService(MockAIService):
    def classify_transaction(self, description: str):
        return {
            "category": "Education",
            "confidence": 0.83,
            "reasoning": "AI inferred an education expense from the transaction description.",
        }


def _register_and_login(client, email="categorization@example.com"):
    client.post(
        "/auth/register",
        json={"email": email, "password": "password123", "full_name": "Categorization User"},
    )
    login_resp = client.post(
        "/auth/login",
        json={"email": email, "password": "password123"},
    )
    return login_resp.json()["access_token"]


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_rule_based_categorization_returns_reasoning():
    result = ExpenseCategorizationService.categorize(
        description="POS-STARBUCKS-COFFEE",
        amount=525.0,
        ai_service=MockAIService(),
    )

    assert result["category"] == "Food"
    assert result["confidence"] == 0.95
    assert "starbucks" in result["reasoning"].lower()


def test_ai_fallback_returns_reasoning_when_no_rule_matches():
    result = ExpenseCategorizationService.categorize(
        description="COURSE PLATFORM MONTHLY FEE",
        amount=1200.0,
        ai_service=FallbackAIService(),
    )

    assert result["category"] == "Education"
    assert result["confidence"] == 0.83
    assert "education" in result["reasoning"].lower()


def test_default_categorization_for_unknown_expense():
    result = ExpenseCategorizationService.categorize(
        description="UNKNOWN MERCHANT FEE",
        ai_service=MockAIService(),
    )

    assert result["category"] == "Miscellaneous"
    assert result["confidence"] == 0.50
    assert "no rule matched" in result["reasoning"].lower()


def test_expense_categorization_api_success(client):
    token = _register_and_login(client)

    response = client.post(
        "/expense-categorization/categorize",
        headers=_auth_headers(token),
        json={
            "description": "ACH-RENT-MUMBAI-APARTMENTS",
            "amount": 25000.0,
            "merchant_name": "Mumbai Apartments",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "Rent"
    assert data["confidence"] == 0.99
    assert "rent" in data["reasoning"].lower()


def test_expense_categorization_api_requires_auth(client):
    response = client.post(
        "/expense-categorization/categorize",
        json={"description": "POS-STARBUCKS-COFFEE"},
    )

    assert response.status_code in (401, 403)


def test_expense_categorization_api_validates_description(client):
    token = _register_and_login(client, "categorization_validation@example.com")

    response = client.post(
        "/expense-categorization/categorize",
        headers=_auth_headers(token),
        json={"description": ""},
    )

    assert response.status_code == 422
