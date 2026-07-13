import pytest
import io

@pytest.fixture
def auth_token(client):
    # Register and login to get a valid token
    client.post(
        "/auth/register",
        json={"email": "invoice_test@example.com", "password": "password123", "full_name": "Invoice Test"}
    )
    login_resp = client.post(
        "/auth/login",
        json={"email": "invoice_test@example.com", "password": "password123"}
    )
    return login_resp.json()["access_token"]

def test_upload_invoice_lifecycle(client, auth_token):
    # 1. Upload Invoice
    invoice_file = ("dummy_invoice.pdf", b"INVOICE ACME VENDOR Grand Total: 29500.00", "application/pdf")
    response = client.post(
        "/invoices/upload",
        headers={"Authorization": f"Bearer {auth_token}"},
        files={"file": invoice_file}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["invoice_number"] == "INV-2026-0042"
    assert data["grand_total"] == 29500.00
    assert data["payment_status"] == "unpaid"
    assert len(data["items"]) == 2
    invoice_id = data["id"]
    
    # 2. Upload duplicate (should fail)
    response_dup = client.post(
        "/invoices/upload",
        headers={"Authorization": f"Bearer {auth_token}"},
        files={"file": invoice_file}
    )
    assert response_dup.status_code == 409
    assert "Duplicate invoice detected" in response_dup.json()["detail"]
    
    # 3. List Invoices
    list_response = client.get(
        "/invoices",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1
    assert list_response.json()[0]["id"] == invoice_id
    
    # 4. Get Invoice details
    get_response = client.get(
        f"/invoices/{invoice_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert get_response.status_code == 200
    assert get_response.json()["invoice_number"] == "INV-2026-0042"
    
    # 5. Delete Invoice
    delete_response = client.delete(
        f"/invoices/{invoice_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert delete_response.status_code == 204
    
    # 6. Verify deleted
    get_deleted = client.get(
        f"/invoices/{invoice_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert get_deleted.status_code == 404


def test_check_duplicate_invoice_endpoint_uses_fuzzy_matching(client, auth_token):
    invoice_file = ("dummy_invoice.pdf", b"INVOICE ACME VENDOR Grand Total: 29500.00", "application/pdf")
    create_response = client.post(
        "/invoices/upload",
        headers={"Authorization": f"Bearer {auth_token}"},
        files={"file": invoice_file}
    )
    assert create_response.status_code == 201

    response = client.post(
        "/invoices/check-duplicate",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "invoice_number": "INV 2026 0042",
            "vendor_name": "Acme Vendor",
            "grand_total": 29500.00,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["is_duplicate"] is True
    assert data["duplicate_invoice"]["id"] == create_response.json()["id"]
