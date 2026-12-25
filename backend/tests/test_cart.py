"""Tests for Cart APIs: add, update quantity, remove, and out-of-stock guard."""

from tests.conftest import register_and_get_headers


def test_cart_crud_and_server_totals(client):
    headers = register_and_get_headers(client)

    # Add Spicy Burger (₹99) x 2
    add_resp = client.post(
        "/api/cart",
        json={"food_item_id": 1, "quantity": 2},
        headers=headers,
    )
    assert add_resp.status_code == 201
    cart = add_resp.json()
    assert cart["total_items"] == 2
    assert cart["subtotal"] == 198.0

    cart_item_id = cart["items"][0]["id"]

    # Update quantity to 3 -> ₹297
    upd_resp = client.put(
        f"/api/cart/{cart_item_id}",
        json={"quantity": 3},
        headers=headers,
    )
    assert upd_resp.status_code == 200
    assert upd_resp.json()["subtotal"] == 297.0

    # Remove item
    del_resp = client.delete(f"/api/cart/{cart_item_id}", headers=headers)
    assert del_resp.status_code == 200
    assert del_resp.json()["total_items"] == 0
    assert del_resp.json()["subtotal"] == 0.0


def test_cannot_add_out_of_stock_item(client):
    headers = register_and_get_headers(client)
    resp = client.post(
        "/api/cart",
        json={"food_item_id": 3, "quantity": 1},
        headers=headers,
    )
    assert resp.status_code == 400
    assert "out of stock" in resp.json()["detail"].lower()
