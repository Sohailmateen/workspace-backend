import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from workspace_backend.schemas.user import UserCreate
from workspace_backend.services.user_service import register_user

def test_register_user_service_duplicate_raises(db_session: Session) -> None:
    payload = UserCreate(email="alice@example.com", password="StrongPassword123!")
    register_user(db_session, payload)

    with pytest.raises(ValueError, match="Email already registered"):
        register_user(db_session, payload)


def test_register_user_endpoint(client: TestClient) -> None:
    response = client.post(
        "/api/v1/users/register",
        json={"email": "bob@example.com", "password": "StrongPassword123!"},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "bob@example.com"
    assert "password" not in data    
    assert "hashed_password" not in data