"""
Authentication Tests for Electronics Shop API
"""

import pytest
import json

# Endpoints
REGISTER_URL = "/api/auth/register"
LOGIN_URL = "/api/auth/login"
PROFILE_URL = "/api/auth/profile"  # Updated from /api/auth/me


# ---------- Helper Functions ----------

def register_user(client, email="test@example.com", password="password123",
                  first_name="Test", last_name="User"):
    """Helper to register a new user"""
    return client.post(
        REGISTER_URL,
        json={
            "email": email,
            "password": password,
            "first_name": first_name,
            "last_name": last_name,
        },
    )


def login_user(client, email="test@example.com", password="password123"):
    """Helper to login a user"""
    return client.post(
        LOGIN_URL,
        json={
            "email": email,
            "password": password,
        },
    )


def get_auth_headers(client, email="test@example.com", password="password123"):
    """Helper to get JWT auth headers"""
    register_user(client, email=email, password=password)
    response = login_user(client, email=email, password=password)

    if response.status_code == 200:
        token = response.get_json()["data"]["access_token"]
        return {"Authorization": f"Bearer {token}"}
    return {}


# ---------- Test Cases ----------

def test_user_registration_success(client):
    """Should register a user successfully"""
    response = register_user(client)
    assert response.status_code == 201

    data = response.get_json()
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "user" in data["data"]
    assert data["data"]["user"]["email"] == "test@example.com"


def test_user_registration_duplicate_email(client):
    """Should fail when registering with duplicate email"""
    register_user(client, email="duplicate@example.com")
    response = register_user(client, email="duplicate@example.com")

    assert response.status_code == 409
    data = response.get_json()
    assert data["success"] is False
    assert "already exists" in data["message"]


def test_user_registration_invalid_data(client):
    """Should reject invalid registration data"""
    response = client.post(
        REGISTER_URL,
        json={
            "email": "invalid-email",
            "password": "123",  # too short
            "first_name": "",
            "last_name": "User",
        },
    )
    assert response.status_code == 400

    data = response.get_json()
    assert data["success"] is False
    assert "errors" in data


def test_register_login_and_profile_flow(client):
    """Should allow register -> login -> profile"""
    # Register
    r = register_user(client)
    assert r.status_code == 201

    # Login
    r = login_user(client)
    assert r.status_code == 200

    token = r.get_json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Profile
    r = client.get(PROFILE_URL, headers=headers)
    assert r.status_code == 200

    profile = r.get_json()
    assert profile["success"] is True
    assert profile["data"]["email"] == "test@example.com"


def test_login_and_invalid_credentials(client):
    """Should login with valid credentials and reject invalid ones"""
    register_user(client, email="login-test@example.com")

    # Valid login
    r = login_user(client, email="login-test@example.com")
    assert r.status_code == 200
    assert "access_token" in r.get_json()["data"]

    # Invalid password
    r = login_user(client, email="login-test@example.com", password="wrongpass")
    assert r.status_code == 401
    assert r.get_json()["success"] is False


def test_protected_route_requires_auth(client):
    """Should reject unauthenticated requests"""
    # No token
    r = client.get(PROFILE_URL)
    assert r.status_code == 401

    # Invalid token
    headers = {"Authorization": "Bearer invalid"}
    r = client.get(PROFILE_URL, headers=headers)
    assert r.status_code == 401


def test_user_login_success(client):
    """Should login successfully"""
    register_user(client, email="login@test.com", password="testpass123")
    response = login_user(client, email="login@test.com", password="testpass123")

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "user" in data["data"]


def test_get_profile_success(client):
    """Should fetch profile with valid token"""
    headers = get_auth_headers(client, email="profile@test.com", password="testpass123")
    response = client.get(PROFILE_URL, headers=headers)

    assert response.status_code == 200
    assert response.get_json()["data"]["email"] == "profile@test.com"


def test_update_profile_success(client):
    """Should update profile successfully"""
    headers = get_auth_headers(client, email="update@test.com", password="testpass123")
    update_data = {"first_name": "Updated", "phone": "+1234567890"}

    response = client.put(PROFILE_URL, json=update_data, headers=headers)
    assert response.status_code == 200

    data = response.get_json()
    assert data["success"] is True
    assert data["data"]["first_name"] == "Updated"
    assert data["data"]["phone"] == "+1234567890"


def test_change_password_success(client):
    """Should change password and allow login with new one"""
    email = "password@test.com"
    old = "oldpass123"
    new = "newpass123"

    headers = get_auth_headers(client, email=email, password=old)
    response = client.post(
        "/api/auth/change-password",
        json={"current_password": old, "new_password": new},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.get_json()["success"] is True

    # Should login with new password
    r = login_user(client, email=email, password=new)
    assert r.status_code == 200
