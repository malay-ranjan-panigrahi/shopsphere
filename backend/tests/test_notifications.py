def register_and_login(client, email):
    user_data = {
        "full_name": "Notification Test User",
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
            "name": "Notification Test Product",
            "description": "Product for notification testing",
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


def create_notification(client, headers):
    order = create_order(client, headers)

    response = client.get(
        "/api/v1/notifications",
        headers=headers
    )
    assert response.status_code == 200

    notifications = response.json()

    notification = next(
        (
            item for item in notifications
            if item["order_id"] == order["id"]
        ),
        None
    )

    assert notification is not None

    return notification


def test_list_notifications(client):
    headers = register_and_login(
        client,
        "listnotifications@example.com"
    )

    notification = create_notification(client, headers)

    response = client.get(
        "/api/v1/notifications",
        headers=headers
    )

    assert response.status_code == 200

    notifications = response.json()

    assert isinstance(notifications, list)
    assert len(notifications) == 1

    result = notifications[0]

    assert result["id"] == notification["id"]
    assert result["notification_type"] == "ORDER_PLACED"
    assert result["is_read"] is False
    assert result["title"]
    assert result["message"]


def test_get_unread_notification_count(client):
    headers = register_and_login(
        client,
        "unreadcount@example.com"
    )

    create_notification(client, headers)

    response = client.get(
        "/api/v1/notifications/unread-count",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["unread_count"] == 1


def test_get_notification_by_id(client):
    headers = register_and_login(
        client,
        "getnotification@example.com"
    )

    notification = create_notification(client, headers)

    response = client.get(
        f"/api/v1/notifications/{notification['id']}",
        headers=headers
    )

    assert response.status_code == 200

    result = response.json()

    assert result["id"] == notification["id"]
    assert result["notification_type"] == "ORDER_PLACED"
    assert result["is_read"] is False
    assert result["user_id"] == notification["user_id"]


def test_mark_notification_as_read(client):
    headers = register_and_login(
        client,
        "markread@example.com"
    )

    notification = create_notification(client, headers)

    response = client.put(
        f"/api/v1/notifications/{notification['id']}/read",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["is_read"] is True

    count_response = client.get(
        "/api/v1/notifications/unread-count",
        headers=headers
    )

    assert count_response.status_code == 200
    assert count_response.json()["unread_count"] == 0


def test_mark_notification_as_read_is_idempotent(client):
    headers = register_and_login(
        client,
        "idempotentread@example.com"
    )

    notification = create_notification(client, headers)

    first_response = client.put(
        f"/api/v1/notifications/{notification['id']}/read",
        headers=headers
    )

    assert first_response.status_code == 200
    assert first_response.json()["is_read"] is True

    second_response = client.put(
        f"/api/v1/notifications/{notification['id']}/read",
        headers=headers
    )

    assert second_response.status_code == 200
    assert second_response.json()["is_read"] is True


def test_get_nonexistent_notification(client):
    headers = register_and_login(
        client,
        "missingnotification@example.com"
    )

    response = client.get(
        "/api/v1/notifications/999999",
        headers=headers
    )

    assert response.status_code == 404


def test_mark_nonexistent_notification_as_read(client):
    headers = register_and_login(
        client,
        "missingreadnotification@example.com"
    )

    response = client.put(
        "/api/v1/notifications/999999/read",
        headers=headers
    )

    assert response.status_code == 404


def test_user_cannot_access_another_users_notification(client):
    user1_headers = register_and_login(
        client,
        "notificationowner@example.com"
    )

    notification = create_notification(client, user1_headers)

    user2_headers = register_and_login(
        client,
        "notificationother@example.com"
    )

    list_response = client.get(
        "/api/v1/notifications",
        headers=user2_headers
    )

    assert list_response.status_code == 200
    assert list_response.json() == []

    detail_response = client.get(
        f"/api/v1/notifications/{notification['id']}",
        headers=user2_headers
    )

    assert detail_response.status_code == 404

    read_response = client.put(
        f"/api/v1/notifications/{notification['id']}/read",
        headers=user2_headers
    )

    assert read_response.status_code == 404


def test_notification_pagination(client):
    headers = register_and_login(
        client,
        "notificationpagination@example.com"
    )

    create_order(client, headers)
    create_order(client, headers)
    create_order(client, headers)

    first_response = client.get(
        "/api/v1/notifications?skip=0&limit=2",
        headers=headers
    )

    second_response = client.get(
        "/api/v1/notifications?skip=2&limit=2",
        headers=headers
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert len(first_response.json()) == 2
    assert len(second_response.json()) == 1


def test_notification_invalid_pagination(client):
    headers = register_and_login(
        client,
        "invalidpagination@example.com"
    )

    negative_skip = client.get(
        "/api/v1/notifications?skip=-1",
        headers=headers
    )

    zero_limit = client.get(
        "/api/v1/notifications?limit=0",
        headers=headers
    )

    excessive_limit = client.get(
        "/api/v1/notifications?limit=101",
        headers=headers
    )

    assert negative_skip.status_code == 422
    assert zero_limit.status_code == 422
    assert excessive_limit.status_code == 422


def test_notifications_require_authentication(client):
    list_response = client.get(
        "/api/v1/notifications"
    )

    count_response = client.get(
        "/api/v1/notifications/unread-count"
    )

    detail_response = client.get(
        "/api/v1/notifications/1"
    )

    read_response = client.put(
        "/api/v1/notifications/1/read"
    )

    assert list_response.status_code == 401
    assert count_response.status_code == 401
    assert detail_response.status_code == 401
    assert read_response.status_code == 401