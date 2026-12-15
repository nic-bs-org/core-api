def _create(client, total="42.50"):
    resp = client.post("/v1/orders", json={"customer_email": "ops@example.com", "total": total})
    assert resp.status_code == 201
    return resp.json()


def test_create_and_get_order(client):
    order = _create(client)
    assert order["status"] == "pending"

    resp = client.get(f"/v1/orders/{order['id']}")
    assert resp.status_code == 200
    assert resp.json()["customer_email"] == "ops@example.com"


def test_rejects_non_positive_total(client):
    resp = client.post("/v1/orders", json={"customer_email": "ops@example.com", "total": "0"})
    assert resp.status_code == 422


def test_cancel_order(client):
    order = _create(client)
    resp = client.post(f"/v1/orders/{order['id']}/cancel")
    assert resp.status_code == 200
    assert resp.json()["status"] == "cancelled"


def test_cannot_ship_cancelled_order(client):
    order = _create(client)
    client.post(f"/v1/orders/{order['id']}/cancel")
    resp = client.post("/v1/shipments", json={"order_id": order["id"], "carrier": "ups"})
    assert resp.status_code == 409


def test_shipment_fulfills_order(client):
    order = _create(client)
    resp = client.post("/v1/shipments", json={"order_id": order["id"], "carrier": "fedex"})
    assert resp.status_code == 201
    assert resp.json()["tracking_number"].startswith("PWFE")
    assert client.get(f"/v1/orders/{order['id']}").json()["status"] == "fulfilled"


def test_missing_order_404(client):
    assert client.get("/v1/orders/9999").status_code == 404
