import pytest

@pytest.fixture
def auth_token(client):
    client.post(
        "/auth/register",
        json={"email": "receipt_test@example.com", "password": "password123", "full_name": "Receipt Test"}
    )
    login_resp = client.post(
        "/auth/login",
        json={"email": "receipt_test@example.com", "password": "password123"}
    )
    return login_resp.json()["access_token"]

def test_upload_receipt_lifecycle(client, auth_token):
    # 1. Upload Receipt
    receipt_file = ("my_starbucks_receipt.png", b"STARBUCKS COFFEE amount: 525.00", "image/png")
    response = client.post(
        "/receipts/upload",
        headers={"Authorization": f"Bearer {auth_token}"},
        files={"file": receipt_file}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["merchant_name"] == "STARBUCKS COFFEE"
    assert data["amount"] == 525.00
    assert data["category"] == "Food"
    assert data["payment_method"] == "UPI"
    receipt_id = data["id"]
    
    # 2. List Receipts
    list_response = client.get(
        "/receipts",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1
    assert list_response.json()[0]["id"] == receipt_id
    
    # 3. Get Receipt details
    get_response = client.get(
        f"/receipts/{receipt_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert get_response.status_code == 200
    assert get_response.json()["merchant_name"] == "STARBUCKS COFFEE"
    
    # 4. Delete Receipt
    delete_response = client.delete(
        f"/receipts/{receipt_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert delete_response.status_code == 204
    
    # 5. Verify deleted
    get_deleted = client.get(
        f"/receipts/{receipt_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert get_deleted.status_code == 404
