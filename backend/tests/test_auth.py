def test_register_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": "testuser@example.com",
            "password": "TestPass@123"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "testuser@example.com"
    assert "password_hash" not in response.json()


def test_duplicate_email(client):
    user_data = {
        "full_name": "Test User",
        "email": "duplicate@example.com",
        "password": "TestPass@123"
    }

    first_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    second_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_success(client):
    user_data = {
        "full_name": "Login User",
        "email": "login@example.com",
        "password": "TestPass@123"
    }

    client.post("/api/v1/auth/register", json=user_data)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"]
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_invalid_password(client):
    user_data = {
        "full_name": "Invalid User",
        "email": "invalid@example.com",
        "password": "TestPass@123"
    }

    client.post("/api/v1/auth/register", json=user_data)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": "WrongPass@123"
        }
    )

    assert response.status_code == 401


def test_current_user_without_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_current_user_with_valid_token(client):
    user_data = {
        "full_name": "Authenticated User",
        "email": "authenticated@example.com",
        "password": "TestPass@123"
    }

    client.post("/api/v1/auth/register", json=user_data)

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"]
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == user_data["email"]