from fastapi.testclient import TestClient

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