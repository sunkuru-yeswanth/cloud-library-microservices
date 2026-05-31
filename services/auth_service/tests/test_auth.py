"""
Tests for Auth Service
=======================
Tests user registration, login, token management, and role-based access.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db


# ── Test Database Setup ─────────────────────────────────────────────────────
# Use SQLite for testing (faster, no PostgreSQL needed)
SQLALCHEMY_TEST_URL = "sqlite:///./test_auth.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Override the database dependency
app.dependency_overrides[get_db] = override_get_db

# Create test tables
Base.metadata.create_all(bind=engine)

# Test client
client = TestClient(app)


# ── Test Data ───────────────────────────────────────────────────────────────

TEST_USER = {
    "email": "test@example.com",
    "username": "testuser",
    "password": "TestPassword123!",
    "full_name": "Test User",
}


# ── Tests ───────────────────────────────────────────────────────────────────

class TestHealthCheck:
    def test_health_endpoint(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestRegistration:
    def test_register_success(self):
        response = client.post("/auth/register", json=TEST_USER)
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["email"] == TEST_USER["email"]
        assert data["user"]["role"] == "member"

    def test_register_duplicate_email(self):
        # First registration
        client.post("/auth/register", json=TEST_USER)
        # Duplicate
        response = client.post("/auth/register", json=TEST_USER)
        assert response.status_code == 409

    def test_register_invalid_email(self):
        bad_user = {**TEST_USER, "email": "not-an-email"}
        response = client.post("/auth/register", json=bad_user)
        assert response.status_code == 422  # Validation error

    def test_register_short_password(self):
        bad_user = {**TEST_USER, "email": "new@test.com", "password": "short"}
        response = client.post("/auth/register", json=bad_user)
        assert response.status_code == 422


class TestLogin:
    def test_login_success(self):
        # Register first
        client.post("/auth/register", json={
            **TEST_USER,
            "email": "login@test.com",
            "username": "loginuser",
        })
        # Login
        response = client.post("/auth/login", json={
            "email": "login@test.com",
            "password": TEST_USER["password"],
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_login_wrong_password(self):
        response = client.post("/auth/login", json={
            "email": TEST_USER["email"],
            "password": "WrongPassword123!",
        })
        assert response.status_code == 401

    def test_login_nonexistent_user(self):
        response = client.post("/auth/login", json={
            "email": "nobody@test.com",
            "password": "anything",
        })
        assert response.status_code == 401


class TestTokenVerification:
    def test_verify_valid_token(self):
        # Register and get token
        reg_response = client.post("/auth/register", json={
            **TEST_USER,
            "email": "verify@test.com",
            "username": "verifyuser",
        })
        token = reg_response.json()["access_token"]

        # Verify token
        response = client.get(
            "/auth/verify",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        assert response.json()["email"] == "verify@test.com"

    def test_verify_invalid_token(self):
        response = client.get(
            "/auth/verify",
            headers={"Authorization": "Bearer invalid-token-here"},
        )
        assert response.status_code == 401


class TestTokenRefresh:
    def test_refresh_token(self):
        # Register and get tokens
        reg_response = client.post("/auth/register", json={
            **TEST_USER,
            "email": "refresh@test.com",
            "username": "refreshuser",
        })
        refresh_token = reg_response.json()["refresh_token"]

        # Use refresh token
        response = client.post("/auth/refresh", json={
            "refresh_token": refresh_token,
        })
        assert response.status_code == 200
        assert "access_token" in response.json()


class TestRolePermissions:
    def test_get_admin_permissions(self):
        response = client.get("/auth/roles/permissions/admin")
        assert response.status_code == 200
        assert response.json()["total_permissions"] > 0

    def test_get_viewer_permissions(self):
        response = client.get("/auth/roles/permissions/viewer")
        assert response.status_code == 200
        # Viewers should have fewer permissions
        data = response.json()
        assert "book:read" in data["permissions"]
        assert "book:create" not in data["permissions"]

    def test_get_invalid_role(self):
        response = client.get("/auth/roles/permissions/invalid_role")
        assert response.status_code == 404
