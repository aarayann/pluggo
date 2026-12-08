from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_register_login_and_me():
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "new@example.com",
            "password": "Str0ngPass!"
        }
    )

    assert response.status_code == 201
    assert response.json()["role"] == "DRIVER"
    assert "password_hash" not in response.json()

    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": "new@example.com",
            "password": "Str0ngPass!"
        }
    )

    assert response.status_code == 200
    token = response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "new@example.com"




def test_duplicate_email(driver):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": driver.email,
            "password": "Str0ngPass!"
        }
    )

    assert response.status_code == 400


def test_wrong_password(driver):
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": driver.email,
            "password": "wrong-password"
        }
    )

    assert response.status_code == 401


def test_unauthenticated_access():
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401




def test_cannot_register_as_admin():
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "fakeadmin@example.com",
            "password": "Str0ngPass!",
            "role": "ADMIN"
        }
    )

    assert response.status_code == 201
    assert response.json()["role"] == "DRIVER"




