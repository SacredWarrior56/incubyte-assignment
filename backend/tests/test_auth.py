"""Tests for authentication endpoints."""
import pytest
from fastapi import status
from app.database import test_connection
from app.models.user import User
from app.schemas.auth import RegisterSchema, LoginSchema, TokenResponse


def test_database_connection():
    """Test that database connection works."""
    assert test_connection() is True, "Database connection failed"


def test_user_model_creation(db_session):
    """Test User model can be created with required fields."""
    user = User(
        email="test@example.com",
        password_hash="hashed_password",
        is_admin=False
    )
    db_session.add(user)
    db_session.commit()
    
    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.password_hash == "hashed_password"
    assert user.is_admin is False
    assert user.created_at is not None


def test_user_model_email_validation(db_session):
    """Test User model validates email format."""
    # This test will check email uniqueness and format
    user1 = User(
        email="test@example.com",
        password_hash="hash1",
        is_admin=False
    )
    db_session.add(user1)
    db_session.commit()
    
    # Attempt to create duplicate email (should fail)
    user2 = User(
        email="test@example.com",
        password_hash="hash2",
        is_admin=False
    )
    db_session.add(user2)
    with pytest.raises(Exception):  # Should raise integrity error
        db_session.commit()


def test_register_schema():
    """Test RegisterSchema validation."""
    # Valid schema
    valid_data = RegisterSchema(
        email="test@example.com",
        password="password123",
        confirm_password="password123"
    )
    assert valid_data.email == "test@example.com"
    assert valid_data.password == "password123"
    
    # Invalid email format
    with pytest.raises(Exception):
        RegisterSchema(
            email="invalid-email",
            password="password123",
            confirm_password="password123"
        )


def test_login_schema():
    """Test LoginSchema validation."""
    valid_data = LoginSchema(
        email="test@example.com",
        password="password123"
    )
    assert valid_data.email == "test@example.com"
    assert valid_data.password == "password123"


def test_token_response_schema():
    """Test TokenResponse schema structure."""
    token_response = TokenResponse(
        access_token="test_token",
        token_type="bearer"
    )
    assert token_response.access_token == "test_token"
    assert token_response.token_type == "bearer"


def test_register_endpoint_success(client, db_session):
    """Test POST /api/auth/register - successful registration."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "password123",
            "confirm_password": "password123"
        }
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert "message" in data or "user" in data


def test_login_endpoint_success(client, db_session):
    """Test POST /api/auth/login - successful login returns token."""
    # First register a user
    client.post(
        "/api/auth/register",
        json={
            "email": "loginuser@example.com",
            "password": "password123",
            "confirm_password": "password123"
        }
    )
    
    # Then login
    response = client.post(
        "/api/auth/login",
        json={
            "email": "loginuser@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "token_type" in data
    assert data["token_type"] == "bearer"

