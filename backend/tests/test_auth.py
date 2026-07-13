import pytest

def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123", "full_name": "Test User"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert "id" in data
    assert data["role"] == "user"

def test_register_duplicate_email(client):
    # First registration
    client.post(
        "/auth/register",
        json={"email": "duplicate@example.com", "password": "password123", "full_name": "User One"}
    )
    # Second registration with same email
    response = client.post(
        "/auth/register",
        json={"email": "duplicate@example.com", "password": "password123", "full_name": "User Two"}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "A user with this email already exists."

def test_login_user(client):
    # Register first
    client.post(
        "/auth/register",
        json={"email": "login@example.com", "password": "password123", "full_name": "Login User"}
    )
    
    # Login
    response = client.post(
        "/auth/login",
        json={"email": "login@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["role"] == "user"

def test_login_invalid_password(client):
    # Register first
    client.post(
        "/auth/register",
        json={"email": "wrongpass@example.com", "password": "password123", "full_name": "Wrong Pass User"}
    )
    
    # Login with wrong password
    response = client.post(
        "/auth/login",
        json={"email": "wrongpass@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"

def test_get_profile_authenticated(client):
    # Register and Login
    email = "profile@example.com"
    client.post(
        "/auth/register",
        json={"email": email, "password": "password123", "full_name": "Profile User"}
    )
    login_resp = client.post(
        "/auth/login",
        json={"email": email, "password": "password123"}
    )
    token = login_resp.json()["access_token"]
    
    # Access profile
    response = client.get(
        "/auth/profile",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == email
    assert data["full_name"] == "Profile User"

def test_get_profile_unauthenticated(client):
    response = client.get("/auth/profile")
    assert response.status_code in (401, 403)

def test_refresh_token(client):
    # Register and Login
    email = "refresh@example.com"
    client.post(
        "/auth/register",
        json={"email": email, "password": "password123", "full_name": "Refresh User"}
    )
    login_resp = client.post(
        "/auth/login",
        json={"email": email, "password": "password123"}
    )
    tokens = login_resp.json()
    refresh_token = tokens["refresh_token"]
    
    # Refresh access token
    response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
