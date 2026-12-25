"""Tests for Auth APIs: register, login, profile, and duplicate/invalid cases."""


def test_register_and_login_flow(client):
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "name": "Santhiya",
            "email": "santhiya@example.com",
            "password": "StrongPassword1",
            "phone": "9876543210",
        },
    )
    assert reg_resp.status_code == 201
    data = reg_resp.json()
    assert data["user"]["email"] == "santhiya@example.com"
    assert data["user"]["role"] == "customer"
    assert "access_token" in data

    # Duplicate email fails
    dup_resp = client.post(
        "/api/auth/register",
        json={"name": "Dup", "email": "santhiya@example.com", "password": "StrongPassword1"},
    )
    assert dup_resp.status_code == 400

    # Login succeeds
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "santhiya@example.com", "password": "StrongPassword1"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    # Profile endpoint works with token
    me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["name"] == "Santhiya"


def test_login_wrong_password_fails(client):
    client.post(
        "/api/auth/register",
        json={"name": "User", "email": "u@example.com", "password": "RightPassword1"},
    )
    resp = client.post(
        "/api/auth/login",
        json={"email": "u@example.com", "password": "WrongPassword"},
    )
    assert resp.status_code == 401


def test_profile_requires_auth(client):
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401
