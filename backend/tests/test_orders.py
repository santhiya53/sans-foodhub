"""Tests for Order APIs: server-side totals, coupons, user isolation, and admin status."""

from tests.conftest import register_and_get_headers


def test_place_order_with_coupon_and_user_isolation(client):
    user1_headers = register_and_get_headers(client, email="user1@test.com", name="User One")
    user2_headers = register_and_get_headers(client, email="user2@test.com", name="User Two")

    # User 1 adds Biryani (₹200) x 1
    client.post("/api/cart", json={"food_item_id": 2, "quantity": 1}, headers=user1_headers)

    # Place order with SAVE10 (10% off -> ₹20 discount, ₹180 total)
    order_resp = client.post(
        "/api/orders",
        json={
            "delivery_address": "123 Anna Nagar, Chennai",
            "phone": "9876543210",
            "payment_method": "dummy_online",
            "coupon_code": "SAVE10",
        },
        headers=user1_headers,
    )
    assert order_resp.status_code == 201
    order = order_resp.json()
    assert order["subtotal"] == 200.0
    assert order["discount_amount"] == 20.0
    assert order["total_amount"] == 180.0
    assert order["payment_status"] == "Paid (Dummy)"
    assert order["status"] == "Placed"

    # Cart should now be empty
    cart_resp = client.get("/api/cart", headers=user1_headers)
    assert cart_resp.json()["total_items"] == 0

    # User 2 cannot see User 1's order
    u2_orders = client.get("/api/orders", headers=user2_headers)
    assert u2_orders.status_code == 200
    assert len(u2_orders.json()) == 0

    u2_single = client.get(f"/api/orders/{order['id']}", headers=user2_headers)
    assert u2_single.status_code == 404


def test_admin_can_update_order_status_customer_cannot(client):
    user_headers = register_and_get_headers(client, email="cust@test.com", name="Customer")
    client.post("/api/cart", json={"food_item_id": 1, "quantity": 2}, headers=user_headers)
    order_resp = client.post(
        "/api/orders",
        json={
            "delivery_address": "45 MG Road, Madurai",
            "phone": "9876500000",
            "payment_method": "cod",
        },
        headers=user_headers,
    )
    order_id = order_resp.json()["id"]

    # Customer cannot call admin endpoint
    forbidden = client.patch(
        f"/api/admin/orders/{order_id}/status",
        json={"status": "Preparing"},
        headers=user_headers,
    )
    assert forbidden.status_code == 403

    # Admin login & status update
    admin_login = client.post(
        "/api/auth/login",
        json={"email": "admin@test.com", "password": "AdminPass123"},
    )
    assert admin_login.status_code == 200
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    upd = client.patch(
        f"/api/admin/orders/{order_id}/status",
        json={"status": "Preparing"},
        headers=admin_headers,
    )
    assert upd.status_code == 200
    assert upd.json()["status"] == "Preparing"
