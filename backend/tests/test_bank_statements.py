"""
Tests for the Bank Statement Processing module.
Covers: CSV upload, PDF upload, list, get, transactions, delete, edge cases.
"""
import pytest
import io
import uuid
import os


# ── Helper: Register + Login + Get Token ───────────────────────────────

def _register_and_login(client, email="banktest@example.com"):
    """Register a user and return the auth token."""
    client.post(
        "/auth/register",
        json={"email": email, "password": "password123", "full_name": "Bank Test User"},
    )
    login_resp = client.post(
        "/auth/login",
        json={"email": email, "password": "password123"},
    )
    return login_resp.json()["access_token"]


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ── Sample CSV Content ─────────────────────────────────────────────────

SAMPLE_CSV = """Date,Description,Debit,Credit,Balance
2026-06-01,Opening Balance,,,100000.00
2026-06-02,Salary Transfer,,75000.00,175000.00
2026-06-04,UPI-SWIGGY-FOOD-ORDER,1500.00,,173500.00
2026-06-06,ACH-RENT-MUMBAI-APARTMENTS,25000.00,,148500.00
2026-06-10,POS-STARBUCKS-COFFEE,525.00,,147975.00
2026-06-12,UPI-OFFICE-ELECTRICITY,4500.00,,143475.00
2026-06-15,INTEREST-CREDIT,,320.00,143795.00
"""

SAMPLE_CSV_ALT_HEADERS = """Transaction Date;Narration;Withdrawal;Deposit;Closing Balance
2026-06-01;Opening Balance;;;100000.00
2026-06-05;NEFT-AMAZON-PURCHASE;2500.00;;97500.00
2026-06-10;Salary;;80000.00;177500.00
"""


# ── Test: CSV Upload ──────────────────────────────────────────────────

class TestBankStatementUpload:
    def test_upload_csv_success(self, client):
        token = _register_and_login(client, "csv_upload@example.com")

        response = client.post(
            "/bank-statements/upload",
            files={"file": ("statement_june.csv", io.BytesIO(SAMPLE_CSV.encode()), "text/csv")},
            headers=_auth_headers(token),
        )

        assert response.status_code == 201, f"Upload failed: {response.json()}"
        data = response.json()
        assert "message" in data
        assert "statement" in data

        stmt = data["statement"]
        assert stmt["total_transactions"] > 0
        assert stmt["total_debit"] > 0
        assert stmt["total_credit"] > 0
        assert len(stmt["transactions"]) == stmt["total_transactions"]

        # Verify categories were assigned
        for txn in stmt["transactions"]:
            assert txn["category"] is not None
            assert txn["source"] == "bank_statement"

    def test_upload_csv_alt_headers(self, client):
        """Test that alternative header names (Narration, Withdrawal, Deposit, etc.) are recognized."""
        token = _register_and_login(client, "csv_alt@example.com")

        response = client.post(
            "/bank-statements/upload",
            files={"file": ("statement.csv", io.BytesIO(SAMPLE_CSV_ALT_HEADERS.encode()), "text/csv")},
            headers=_auth_headers(token),
        )

        assert response.status_code == 201
        stmt = response.json()["statement"]
        assert stmt["total_transactions"] >= 2  # At least the non-opening rows

    def test_upload_unsupported_format(self, client):
        token = _register_and_login(client, "unsupported@example.com")

        response = client.post(
            "/bank-statements/upload",
            files={"file": ("statement.xlsx", io.BytesIO(b"fake content"), "application/octet-stream")},
            headers=_auth_headers(token),
        )

        assert response.status_code == 400
        assert "Unsupported" in response.json()["detail"]

    def test_upload_empty_csv(self, client):
        token = _register_and_login(client, "empty_csv@example.com")

        empty_csv = "Date,Description,Debit,Credit,Balance\n"

        response = client.post(
            "/bank-statements/upload",
            files={"file": ("empty.csv", io.BytesIO(empty_csv.encode()), "text/csv")},
            headers=_auth_headers(token),
        )

        assert response.status_code == 422
        assert "Could not parse" in response.json()["detail"]

    def test_upload_unauthenticated(self, client):
        response = client.post(
            "/bank-statements/upload",
            files={"file": ("statement.csv", io.BytesIO(SAMPLE_CSV.encode()), "text/csv")},
        )
        assert response.status_code in (401, 403)


# ── Test: List Statements ─────────────────────────────────────────────

class TestListStatements:
    def test_list_empty(self, client):
        token = _register_and_login(client, "list_empty@example.com")

        response = client.get(
            "/bank-statements",
            headers=_auth_headers(token),
        )

        assert response.status_code == 200
        assert response.json() == []

    def test_list_after_upload(self, client):
        token = _register_and_login(client, "list_after@example.com")

        # Upload a statement
        client.post(
            "/bank-statements/upload",
            files={"file": ("statement.csv", io.BytesIO(SAMPLE_CSV.encode()), "text/csv")},
            headers=_auth_headers(token),
        )

        response = client.get(
            "/bank-statements",
            headers=_auth_headers(token),
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["total_transactions"] > 0


# ── Test: Get Single Statement ────────────────────────────────────────

class TestGetStatement:
    def test_get_statement_with_transactions(self, client):
        token = _register_and_login(client, "get_stmt@example.com")

        # Upload
        upload_resp = client.post(
            "/bank-statements/upload",
            files={"file": ("statement.csv", io.BytesIO(SAMPLE_CSV.encode()), "text/csv")},
            headers=_auth_headers(token),
        )
        stmt_id = upload_resp.json()["statement"]["id"]

        # Get
        response = client.get(
            f"/bank-statements/{stmt_id}",
            headers=_auth_headers(token),
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == stmt_id
        assert len(data["transactions"]) > 0

    def test_get_statement_not_found(self, client):
        token = _register_and_login(client, "get_404@example.com")
        fake_id = str(uuid.uuid4())

        response = client.get(
            f"/bank-statements/{fake_id}",
            headers=_auth_headers(token),
        )

        assert response.status_code == 404


# ── Test: Get Statement Transactions ──────────────────────────────────

class TestGetTransactions:
    def test_get_transactions(self, client):
        token = _register_and_login(client, "get_txns@example.com")

        # Upload
        upload_resp = client.post(
            "/bank-statements/upload",
            files={"file": ("statement.csv", io.BytesIO(SAMPLE_CSV.encode()), "text/csv")},
            headers=_auth_headers(token),
        )
        stmt_id = upload_resp.json()["statement"]["id"]

        # Get transactions
        response = client.get(
            f"/bank-statements/{stmt_id}/transactions",
            headers=_auth_headers(token),
        )

        assert response.status_code == 200
        txns = response.json()
        assert len(txns) > 0

        # Verify transaction structure
        txn = txns[0]
        assert "transaction_date" in txn
        assert "description" in txn
        assert "category" in txn
        assert "source" in txn
        assert txn["source"] == "bank_statement"


# ── Test: Delete Statement ────────────────────────────────────────────

class TestDeleteStatement:
    def test_delete_statement(self, client):
        token = _register_and_login(client, "delete_stmt@example.com")

        # Upload
        upload_resp = client.post(
            "/bank-statements/upload",
            files={"file": ("statement.csv", io.BytesIO(SAMPLE_CSV.encode()), "text/csv")},
            headers=_auth_headers(token),
        )
        stmt_id = upload_resp.json()["statement"]["id"]

        # Delete
        response = client.delete(
            f"/bank-statements/{stmt_id}",
            headers=_auth_headers(token),
        )
        assert response.status_code == 204

        # Verify gone
        response = client.get(
            f"/bank-statements/{stmt_id}",
            headers=_auth_headers(token),
        )
        assert response.status_code == 404

    def test_delete_not_found(self, client):
        token = _register_and_login(client, "del_404@example.com")
        fake_id = str(uuid.uuid4())

        response = client.delete(
            f"/bank-statements/{fake_id}",
            headers=_auth_headers(token),
        )

        assert response.status_code == 404


# ── Test: Categorization ──────────────────────────────────────────────

class TestCategorization:
    def test_known_merchants_categorized(self, client):
        """Verify that known merchants (Swiggy, Starbucks, Rent) get correct categories."""
        token = _register_and_login(client, "categorize@example.com")

        response = client.post(
            "/bank-statements/upload",
            files={"file": ("statement.csv", io.BytesIO(SAMPLE_CSV.encode()), "text/csv")},
            headers=_auth_headers(token),
        )

        assert response.status_code == 201
        txns = response.json()["statement"]["transactions"]

        categories = {txn["description"]: txn["category"] for txn in txns}

        # Swiggy should be Food
        swiggy_txn = [t for t in txns if "SWIGGY" in t["description"].upper()]
        if swiggy_txn:
            assert swiggy_txn[0]["category"] == "Food"

        # Starbucks should be Food
        starbucks_txn = [t for t in txns if "STARBUCKS" in t["description"].upper()]
        if starbucks_txn:
            assert starbucks_txn[0]["category"] == "Food"

        # Rent should be Rent
        rent_txn = [t for t in txns if "RENT" in t["description"].upper()]
        if rent_txn:
            assert rent_txn[0]["category"] == "Rent"


# ── Unit Tests: Service internals ─────────────────────────────────────

class TestServiceInternals:
    def test_parse_csv_standard(self):
        from services.bank_statement_service import BankStatementService

        rows = BankStatementService._parse_csv(SAMPLE_CSV)
        assert len(rows) >= 5  # 7 lines minus header minus opening balance edge case

    def test_parse_csv_alt_delimiters(self):
        from services.bank_statement_service import BankStatementService

        rows = BankStatementService._parse_csv(SAMPLE_CSV_ALT_HEADERS)
        assert len(rows) >= 2

    def test_normalize_transaction(self):
        from services.bank_statement_service import BankStatementService

        raw = {
            "date": "2026-06-04",
            "description": "UPI-SWIGGY-FOOD-ORDER",
            "debit": "1,500.00",
            "credit": "",
            "balance": "173500.00",
        }

        result = BankStatementService._normalize_transaction(raw)
        assert result is not None
        assert result["debit"] == 1500.00
        assert result["credit"] == 0.0
        assert result["merchant_name"] is not None

    def test_normalize_bad_date(self):
        from services.bank_statement_service import BankStatementService

        raw = {"date": "not-a-date", "description": "test", "debit": "", "credit": "", "balance": ""}
        result = BankStatementService._normalize_transaction(raw)
        assert result is None

    def test_parse_amount_variants(self):
        from services.bank_statement_service import BankStatementService

        assert BankStatementService._parse_amount("1,500.00") == 1500.00
        assert BankStatementService._parse_amount("₹25,000") == 25000.0
        assert BankStatementService._parse_amount("") == 0.0
        assert BankStatementService._parse_amount("-") == 0.0
        assert BankStatementService._parse_amount("$99.99") == 99.99

    def test_extract_merchant(self):
        from services.bank_statement_service import BankStatementService

        assert BankStatementService._extract_merchant("UPI-SWIGGY-FOOD-ORDER") is not None
        assert "SWIGGY" in BankStatementService._extract_merchant("UPI-SWIGGY-FOOD-ORDER").upper()
        assert BankStatementService._extract_merchant("POS-STARBUCKS-COFFEE") is not None
        assert BankStatementService._extract_merchant("Opening Balance") is None

    def test_parse_date_formats(self):
        from services.bank_statement_service import BankStatementService

        assert BankStatementService._parse_date("2026-06-15") is not None
        assert BankStatementService._parse_date("15/06/2026") is not None
        assert BankStatementService._parse_date("15-06-2026") is not None
        assert BankStatementService._parse_date("garbage") is None
        assert BankStatementService._parse_date("") is None
