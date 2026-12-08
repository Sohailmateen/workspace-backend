import pytest
from fastapi.testclient import TestClient
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from workspace_backend.models.user import User, UserRole
from workspace_backend.api.permissions import require_role

def test_login_success(client: TestClient):
    #Register a user first
    client.post(
        "/api/v1/users/register",
        json={
            "email": "alice@example.com",
            "password": "StrongPassword123!"
        }
    )
    
    # Login users form data, not JSON
    response = client.post(
        "/api/v1/users/login",
        data={
            "username": "alice@example.com",
            "password": "StrongPassword123!"
        }
    )
    assert response.status_code == 200
    
    data = response.json()
    
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer" 
    
def test_login_invalid_password(client: TestClient):
    client.post(
        "/api/v1/users/register",
        json={
            "email": "alice@example.com",
            "password": "StrongPassword123!"
        }
    )
    
    response = client.post(
        "/api/v1/users/login",
        data={
            "username": "alice@example.com",
            "password": "WrongPassword123!"
        }
    )
    
    assert response.status_code == 401
    
    
def test_me_without_token(client: TestClient):
    response = client.get("/api/v1/users/me")
    
    assert response.status_code == 401
    
def test_me_with_valid_token(client: TestClient):
    client.post(
        "/api/v1/users/register",
        json={
            "email": "alice@example.com",
            "password": "StrongPassword123!"
        }
    )

    login_response = client.post(
        "/api/v1/users/login",
        data={
            "username": "alice@example.com",
            "password": "StrongPassword123!"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "alice@example.com"
    assert "hashed_password" not in response.json()
    
def create_test_user(client):
    client.post(
        "/api/v1/users/register",
        json={
            "email": "security@example.com",
            "password": "StrongPassword123!"
        }
    )

    response = client.post(
        "/api/v1/users/login",
        data={
            "username": "security@example.com",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 200
    return response.json()


def test_refresh_token_rotation(client):
    tokens = create_test_user(client)

    old_refresh_token = tokens["refresh_token"]

    response = client.post(
        "/api/v1/users/refresh",
        json={"refresh_token": old_refresh_token}
    )

    assert response.status_code == 200

    new_tokens = response.json()

    assert new_tokens["access_token"]
    assert new_tokens["refresh_token"]
    assert new_tokens["refresh_token"] != old_refresh_token

    # Old refresh token must no longer work
    old_response = client.post(
        "/api/v1/users/refresh",
        json={"refresh_token": old_refresh_token}
    )

    assert old_response.status_code == 401
    
    
def test_logout_revokes_refresh_token(client):
    tokens = create_test_user(client)

    refresh_token = tokens["refresh_token"]

    response = client.post(
        "/api/v1/users/logout",
        json={"refresh_token": refresh_token}
    )

    assert response.status_code in (200, 204)

    # Revoked token must not be reusable
    refresh_response = client.post(
        "/api/v1/users/refresh",
        json={"refresh_token": refresh_token}
    )

    assert refresh_response.status_code == 401
    

def test_member_cannot_access_admin_functionality(db_session):
    user = User(
        email="member@example.com",
        hashed_password="test-hash",
        role=UserRole.MEMBER,
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    admin_checker = require_role(UserRole.ADMIN)

    with pytest.raises(HTTPException) as exc:
        admin_checker(user)

    assert exc.value.status_code == 403
    
def test_admin_can_access_admin_functionality(db_session):
    user = User(
        email="admin@example.com",
        hashed_password="test-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    admin_checker = require_role(UserRole.ADMIN)

    result = admin_checker(user)

    assert result == user
    
def test_products_require_authentication(client):
    response = client.get("/api/v1/products")

    assert response.status_code == 401


def test_projects_require_authentication(client):
    response = client.get("/api/v1/projects")

    assert response.status_code == 401
    
def test_authenticated_user_can_access_products(client):
    tokens = create_test_user(client)

    response = client.get(
        "/api/v1/products",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        }
    )

    assert response.status_code == 200
    
def test_authenticated_user_can_access_projects(client):
    tokens = create_test_user(client)

    response = client.get(
        "/api/v1/projects",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        }
    )

    assert response.status_code == 200