def register_and_login(client, email):
    """Register a user and return JWT authorization headers."""

    user_data = {
        "full_name": "Cart Test User",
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


def create_test_product(
    client,
    headers,
    name="Test Product",
    price=999.00,
    stock=10
):
    """Create a product and return its ID."""

    response = client.post(
        "/api/v1/products/",
        headers=headers,
        json={
            "name": name,
            "description": "Product for automated testing",
            "price": price,
            "stock": stock
        }
    )

    assert response.status_code == 201

    return response.json()["id"]


# TEST 1: Get Empty Cart

def test_get_empty_cart(client):

    headers = register_and_login(
        client,
        "emptycart@example.com"
    )

    response = client.get(
        "/api/v1/cart",
        headers=headers
    )

    assert response.status_code == 200

    cart = response.json()

    assert cart["cart_id"] > 0
    assert cart["items"] == []
    assert cart["total_items"] == 0
    assert cart["total_price"] == "0.00"


# TEST 2: Add Product to Cart

def test_add_product_to_cart(client):

    headers = register_and_login(
        client,
        "addcart@example.com"
    )

    product_id = create_test_product(
        client,
        headers,
        name="Wireless Mouse",
        price=799.00,
        stock=10
    )

    response = client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    assert response.status_code == 200

    cart = response.json()

    assert len(cart["items"]) == 1
    assert cart["items"][0]["product_id"] == product_id
    assert cart["items"][0]["quantity"] == 2
    assert cart["items"][0]["subtotal"] == "1598.00"
    assert cart["total_items"] == 2
    assert cart["total_price"] == "1598.00"


# TEST 3: Add Same Product Again

def test_add_same_product_twice(client):

    headers = register_and_login(
        client,
        "duplicatecart@example.com"
    )

    product_id = create_test_product(
        client,
        headers,
        price=100.00,
        stock=10
    )

    first_response = client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    second_response = client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 3
        }
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    cart = second_response.json()

    assert len(cart["items"]) == 1
    assert cart["items"][0]["quantity"] == 5
    assert cart["items"][0]["subtotal"] == "500.00"
    assert cart["total_items"] == 5
    assert cart["total_price"] == "500.00"


# TEST 4: Update Cart Item Quantity

def test_update_cart_item_quantity(client):

    headers = register_and_login(
        client,
        "updatecart@example.com"
    )

    product_id = create_test_product(
        client,
        headers,
        price=500.00,
        stock=10
    )

    client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    response = client.put(
        f"/api/v1/cart/items/{product_id}",
        headers=headers,
        json={
            "quantity": 5
        }
    )

    assert response.status_code == 200

    cart = response.json()

    assert cart["items"][0]["quantity"] == 5
    assert cart["items"][0]["subtotal"] == "2500.00"
    assert cart["total_price"] == "2500.00"


# TEST 5: Add More Quantity Than Available Stock

def test_add_product_exceeding_stock(client):

    headers = register_and_login(
        client,
        "stockadd@example.com"
    )

    product_id = create_test_product(
        client,
        headers,
        stock=3
    )

    response = client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 4
        }
    )

    assert response.status_code == 409

    assert response.json() == {
        "detail": "Insufficient product stock"
    }


# TEST 6: Update Quantity Beyond Available Stock

def test_update_cart_quantity_exceeding_stock(client):

    headers = register_and_login(
        client,
        "stockupdate@example.com"
    )

    product_id = create_test_product(
        client,
        headers,
        stock=3
    )

    client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    response = client.put(
        f"/api/v1/cart/items/{product_id}",
        headers=headers,
        json={
            "quantity": 4
        }
    )

    assert response.status_code == 409

    assert response.json() == {
        "detail": "Insufficient product stock"
    }

    # Verify original quantity remains unchanged

    cart_response = client.get(
        "/api/v1/cart",
        headers=headers
    )

    assert cart_response.status_code == 200
    assert cart_response.json()["items"][0]["quantity"] == 2


# TEST 7: Remove Product From Cart

def test_remove_cart_item(client):

    headers = register_and_login(
        client,
        "removecart@example.com"
    )

    product_id = create_test_product(
        client,
        headers
    )

    client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    response = client.delete(
        f"/api/v1/cart/items/{product_id}",
        headers=headers
    )

    assert response.status_code == 200

    cart = response.json()

    assert cart["items"] == []
    assert cart["total_items"] == 0
    assert cart["total_price"] == "0.00"


# TEST 8: Add Nonexistent Product

def test_add_nonexistent_product(client):

    headers = register_and_login(
        client,
        "invalidproduct@example.com"
    )

    response = client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": 999999,
            "quantity": 1
        }
    )

    assert response.status_code == 404


# TEST 9: Update and Remove Product Not in Cart

def test_cart_item_not_found(client):

    headers = register_and_login(
        client,
        "missingitem@example.com"
    )

    # Create an empty cart
    client.get(
        "/api/v1/cart",
        headers=headers
    )

    update_response = client.put(
        "/api/v1/cart/items/999999",
        headers=headers,
        json={
            "quantity": 2
        }
    )

    assert update_response.status_code == 404

    delete_response = client.delete(
        "/api/v1/cart/items/999999",
        headers=headers
    )

    assert delete_response.status_code == 404


# TEST 10: Cart APIs Require Authentication

def test_cart_requires_authentication(client):

    # GET cart
    get_response = client.get(
        "/api/v1/cart"
    )

    # POST cart item
    post_response = client.post(
        "/api/v1/cart/items",
        json={
            "product_id": 1,
            "quantity": 1
        }
    )

    # PUT cart item
    put_response = client.put(
        "/api/v1/cart/items/1",
        json={
            "quantity": 2
        }
    )

    # DELETE cart item
    delete_response = client.delete(
        "/api/v1/cart/items/1"
    )

    assert get_response.status_code == 401
    assert post_response.status_code == 401
    assert put_response.status_code == 401
    assert delete_response.status_code == 401


# TEST 11: Users Cannot Access Each Other's Carts

def test_cart_user_isolation(client):

    user1_headers = register_and_login(
        client,
        "customer1@example.com"
    )

    user2_headers = register_and_login(
        client,
        "customer2@example.com"
    )

    product_id = create_test_product(
        client,
        user1_headers,
        name="Private Cart Product"
    )

    # User 1 adds product
    add_response = client.post(
        "/api/v1/cart/items",
        headers=user1_headers,
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    assert add_response.status_code == 200

    # User 2 retrieves their own cart
    response = client.get(
        "/api/v1/cart",
        headers=user2_headers
    )

    assert response.status_code == 200

    cart = response.json()

    assert cart["items"] == []
    assert cart["total_items"] == 0
    assert cart["total_price"] == "0.00"