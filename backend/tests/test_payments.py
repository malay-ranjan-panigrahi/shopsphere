from types import SimpleNamespace


def register_and_login(client, email):
    user_data = {
        "full_name": "Payment Test User",
        "email": email,
        "password": "TestPass@123"
    }

    register_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": user_data["password"]
        }
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_order(client, headers):
    product_response = client.post(
        "/api/v1/products/",
        headers=headers,
        json={
            "name": "Payment Test Product",
            "description": "Product for payment testing",
            "price": 1499.00,
            "stock": 10
        }
    )
    assert product_response.status_code == 201

    product_id = product_response.json()["id"]

    cart_response = client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 1
        }
    )
    assert cart_response.status_code == 200

    order_response = client.post(
        "/api/v1/orders",
        headers=headers
    )
    assert order_response.status_code == 201

    return order_response.json()


def mock_gateway_result(monkeypatch, status):
    def fake_process_payment(amount, payment_method):
        return SimpleNamespace(
            status=status,
            provider_reference=f"TEST-{status}-{payment_method}"
        )

    monkeypatch.setattr(
        "app.services.payment.mock_payment_gateway.process_payment",
        fake_process_payment
    )


def test_payment_success_confirms_order(client, monkeypatch):
    headers = register_and_login(
        client,
        "paymentsuccess@example.com"
    )

    order = create_order(client, headers)

    mock_gateway_result(monkeypatch, "SUCCESS")

    response = client.post(
        "/api/v1/payments",
        headers=headers,
        json={
            "order_id": order["id"],
            "payment_method": "UPI"
        }
    )

    assert response.status_code == 201

    payment = response.json()

    assert payment["order_id"] == order["id"]
    assert payment["amount"] == "1499.00"
    assert payment["payment_method"] == "UPI"
    assert payment["status"] == "SUCCESS"
    assert payment["provider_reference"] == "TEST-SUCCESS-UPI"

    order_response = client.get(
        f"/api/v1/orders/{order['id']}",
        headers=headers
    )

    assert order_response.status_code == 200
    assert order_response.json()["status"] == "CONFIRMED"


def test_payment_failure_keeps_order_pending(client, monkeypatch):
    headers = register_and_login(
        client,
        "paymentfailure@example.com"
    )

    order = create_order(client, headers)

    mock_gateway_result(monkeypatch, "FAILED")

    response = client.post(
        "/api/v1/payments",
        headers=headers,
        json={
            "order_id": order["id"],
            "payment_method": "CARD"
        }
    )

    assert response.status_code == 201

    payment = response.json()

    assert payment["order_id"] == order["id"]
    assert payment["status"] == "FAILED"
    assert payment["payment_method"] == "CARD"

    order_response = client.get(
        f"/api/v1/orders/{order['id']}",
        headers=headers
    )

    assert order_response.status_code == 200
    assert order_response.json()["status"] == "PENDING"


def test_get_payment_by_id(client, monkeypatch):
    headers = register_and_login(
        client,
        "getpayment@example.com"
    )

    order = create_order(client, headers)

    mock_gateway_result(monkeypatch, "SUCCESS")

    payment_response = client.post(
        "/api/v1/payments",
        headers=headers,
        json={
            "order_id": order["id"],
            "payment_method": "UPI"
        }
    )

    assert payment_response.status_code == 201

    payment_id = payment_response.json()["id"]

    response = client.get(
        f"/api/v1/payments/{payment_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == payment_id
    assert response.json()["order_id"] == order["id"]
    assert response.json()["status"] == "SUCCESS"


def test_get_nonexistent_payment(client):
    headers = register_and_login(
        client,
        "missingpayment@example.com"
    )

    response = client.get(
        "/api/v1/payments/999999",
        headers=headers
    )

    assert response.status_code == 404


def test_user_cannot_view_another_users_payment(client, monkeypatch):
    user1_headers = register_and_login(
        client,
        "paymentowner@example.com"
    )

    order = create_order(client, user1_headers)

    mock_gateway_result(monkeypatch, "SUCCESS")

    payment_response = client.post(
        "/api/v1/payments",
        headers=user1_headers,
        json={
            "order_id": order["id"],
            "payment_method": "UPI"
        }
    )

    assert payment_response.status_code == 201

    payment_id = payment_response.json()["id"]

    user2_headers = register_and_login(
        client,
        "paymentother@example.com"
    )

    response = client.get(
        f"/api/v1/payments/{payment_id}",
        headers=user2_headers
    )

    assert response.status_code == 404


def test_user_cannot_pay_another_users_order(client, monkeypatch):
    user1_headers = register_and_login(
        client,
        "orderowner@example.com"
    )

    order = create_order(client, user1_headers)

    user2_headers = register_and_login(
        client,
        "orderother@example.com"
    )

    mock_gateway_result(monkeypatch, "SUCCESS")

    response = client.post(
        "/api/v1/payments",
        headers=user2_headers,
        json={
            "order_id": order["id"],
            "payment_method": "UPI"
        }
    )

    assert response.status_code == 404


def test_payment_requires_authentication(client):
    create_response = client.post(
        "/api/v1/payments",
        json={
            "order_id": 1,
            "payment_method": "UPI"
        }
    )

    get_response = client.get(
        "/api/v1/payments/1"
    )

    assert create_response.status_code == 401
    assert get_response.status_code == 401