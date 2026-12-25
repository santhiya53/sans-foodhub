"""Tests for Auth APIs: register, login, profile, validation, and role guards."""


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

    # Duplicate email fails with clear error
    dup_resp = client.post(
        "/api/auth/register",
        json={"name": "Dup", "email": "santhiya@example.com", "password": "StrongPassword1"},
    )
    assert dup_resp.status_code == 400
    assert "already exists" in dup_resp.json()["detail"].lower()

    # Login succeeds
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "santhiya@example.com", "password": "StrongPassword1"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    # Profile endpoint works with token (simulates staying logged in on refresh)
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
    assert "invalid email or password" in resp.json()["detail"].lower()


def test_empty_and_invalid_fields_rejected(client):
    resp = client.post(
        "/api/auth/register",
        json={"name": "", "email": "not-an-email", "password": "123"},
    )
    assert resp.status_code == 422


def test_protected_routes_require_auth_and_admin_role(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/cart").status_code == 401
    assert client.get("/api/orders").status_code == 401
    assert client.get("/api/admin/dashboard").status_code == 401

    # Customer cannot access admin dashboard
    reg = client.post(
        "/api/auth/register",
        json={"name": "Cust", "email": "cust_auth@test.com", "password": "Password123"},
    )
    cust_headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    assert client.get("/api/admin/dashboard", headers=cust_headers).status_code == 403
