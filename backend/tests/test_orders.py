def register_and_login(client, email):
    """Register user and return authorization headers."""

    user_data = {
        "full_name": "Order Test User",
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

    return {
        "Authorization": f"Bearer {token}"
    }


def create_product(client, headers, stock=10):
    """Create a product for order testing."""

    response = client.post(
        "/api/v1/products/",
        headers=headers,
        json={
            "name": "Order Test Keyboard",
            "description": "Mechanical keyboard",
            "price": 1499.00,
            "stock": stock
        }
    )

    assert response.status_code == 201

    return response.json()


def create_order_with_product(client, headers, quantity=2):
    """Create product, add to cart and place order."""

    product = create_product(client, headers)

    product_id = product["id"]

    cart_response = client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": quantity
        }
    )

    assert cart_response.status_code == 200

    order_response = client.post(
        "/api/v1/orders",
        headers=headers
    )

    assert order_response.status_code == 201

    return product_id, order_response


# TEST 1: Create Order Successfully

def test_create_order(client):

    headers = register_and_login(
        client,
        "createorder@example.com"
    )

    product_id, response = create_order_with_product(
        client,
        headers,
        quantity=2
    )

    assert response.status_code == 201

    order = response.json()

    assert order["user_id"] > 0
    assert order["total_amount"] == "2998.00"
    assert order["status"] == "PENDING"
    assert len(order["items"]) == 1

    assert order["items"][0]["product_id"] == product_id
    assert order["items"][0]["quantity"] == 2
    assert order["items"][0]["subtotal"] == "2998.00"


# TEST 2: Verify Inventory Deduction

def test_order_reduces_product_stock(client):

    headers = register_and_login(
        client,
        "stockorder@example.com"
    )

    product_id, order_response = create_order_with_product(
        client,
        headers,
        quantity=3
    )

    assert order_response.status_code == 201

    product_response = client.get(
        f"/api/v1/products/{product_id}"
    )

    assert product_response.status_code == 200

    product = product_response.json()

    assert product["stock"] == 7


# TEST 3: Verify Cart Clears After Checkout

def test_order_clears_cart(client):

    headers = register_and_login(
        client,
        "clearcartorder@example.com"
    )

    create_order_with_product(
        client,
        headers,
        quantity=2
    )

    cart_response = client.get(
        "/api/v1/cart",
        headers=headers
    )

    assert cart_response.status_code == 200

    cart = cart_response.json()

    assert cart["items"] == []
    assert cart["total_items"] == 0
    assert cart["total_price"] == "0.00"


# TEST 4: Get Order By ID

def test_get_order_by_id(client):

    headers = register_and_login(
        client,
        "getorder@example.com"
    )

    _, order_response = create_order_with_product(
        client,
        headers,
        quantity=1
    )

    order_id = order_response.json()["id"]

    response = client.get(
        f"/api/v1/orders/{order_id}",
        headers=headers
    )

    assert response.status_code == 200

    order = response.json()

    assert order["id"] == order_id
    assert order["status"] == "PENDING"
    assert order["total_amount"] == "1499.00"


# TEST 5: Get All Orders

def test_get_all_orders(client):

    headers = register_and_login(
        client,
        "listorders@example.com"
    )

    _, order_response = create_order_with_product(
        client,
        headers,
        quantity=1
    )

    order_id = order_response.json()["id"]

    response = client.get(
        "/api/v1/orders",
        headers=headers
    )

    assert response.status_code == 200

    orders = response.json()

    assert isinstance(orders, list)

    order_ids = [order["id"] for order in orders]

    assert order_id in order_ids


# TEST 6: Get Nonexistent Order

def test_get_nonexistent_order(client):

    headers = register_and_login(
        client,
        "missingorder@example.com"
    )

    response = client.get(
        "/api/v1/orders/999999",
        headers=headers
    )

    assert response.status_code == 404


# TEST 7: Orders API Requires Authentication

def test_orders_require_authentication(client):

    # Create order without token
    create_response = client.post(
        "/api/v1/orders"
    )

    # Get orders without token
    list_response = client.get(
        "/api/v1/orders"
    )

    # Get individual order without token
    detail_response = client.get(
        "/api/v1/orders/1"
    )

    assert create_response.status_code == 401
    assert list_response.status_code == 401
    assert detail_response.status_code == 401