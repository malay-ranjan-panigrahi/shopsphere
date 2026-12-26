def test_create_product(client):

    user_data = {
        "full_name": "Product Test User",
        "email": "productadmin@example.com",
        "password": "TestPass@123"
    }

    # Step 1: Register user
    register_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert register_response.status_code == 201

    # Step 2: Login user
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"]
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Step 3: Create product
    response = client.post(
        "/api/v1/products/",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "name": "Mechanical Keyboard",
            "description": "RGB Mechanical Gaming Keyboard",
            "price": 1499.00,
            "stock": 10
        }
    )

    # Step 4: Verify response
    assert response.status_code == 201

    product = response.json()

    assert product["name"] == "Mechanical Keyboard"
    assert product["price"] == "1499.00"
    assert product["stock"] == 10
    assert product["is_active"] is True

def test_get_product_by_id(client):

    user_data = {
        "full_name": "Product Test User",
        "email": "getproduct@example.com",
        "password": "TestPass@123"
    }

    # Register user
    client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    # Login user
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"]
        }
    )

    token = login_response.json()["access_token"]

    # Create product
    create_response = client.post(
        "/api/v1/products/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Wireless Mouse",
            "description": "Bluetooth Wireless Mouse",
            "price": 799.00,
            "stock": 25
        }
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["id"]

    # Retrieve product
    response = client.get(
        f"/api/v1/products/{product_id}"
    )

    # Verify response
    assert response.status_code == 200
    assert response.json()["id"] == product_id
    assert response.json()["name"] == "Wireless Mouse"
    assert response.json()["price"] == "799.00"
    assert response.json()["stock"] == 25

def test_list_products_when_empty(client, db_session):
    response = client.get("/api/v1/products/")

    assert response.status_code == 200
    assert response.json() == []

def test_list_products_with_zero_limit(client):
    response = client.get(
        "/api/v1/products/",
        params={"limit": 0}
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Invalid pagination parameters"
    }

def test_update_product(client):

    user_data = {
        "full_name": "Update Test User",
        "email": "updateproduct@example.com",
        "password": "TestPass@123"
    }

    # Register user
    register_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert register_response.status_code == 201

    # Login user
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"]
        }
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Create product
    create_response = client.post(
        "/api/v1/products/",
        headers=headers,
        json={
            "name": "Gaming Mouse",
            "description": "RGB Gaming Mouse",
            "price": 999.00,
            "stock": 20
        }
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["id"]

    # Update product
    update_response = client.put(
        f"/api/v1/products/{product_id}",
        headers=headers,
        json={
            "price": 799.00,
            "stock": 15
        }
    )

    assert update_response.status_code == 200

    updated_product = update_response.json()

    # Verify updated fields
    assert updated_product["price"] == "799.00"
    assert updated_product["stock"] == 15

    # Verify unchanged fields
    assert updated_product["name"] == "Gaming Mouse"
    assert updated_product["description"] == "RGB Gaming Mouse"
    assert updated_product["is_active"] is True

def test_delete_product(client):

    user_data = {
        "full_name": "Delete Test User",
        "email": "deleteproduct@example.com",
        "password": "TestPass@123"
    }

    # Register user
    register_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert register_response.status_code == 201

    # Login user
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"]
        }
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Create product
    create_response = client.post(
        "/api/v1/products/",
        headers=headers,
        json={
            "name": "Test Headphones",
            "description": "Wireless headphones",
            "price": 1999.00,
            "stock": 10
        }
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["id"]

    # Delete product
    delete_response = client.delete(
        f"/api/v1/products/{product_id}",
        headers=headers
    )

    assert delete_response.status_code == 200
    assert delete_response.json() == {
        "message": "Product deleted successfully"
    }

    # Verify deleted product cannot be retrieved
    get_response = client.get(
        f"/api/v1/products/{product_id}"
    )

    assert get_response.status_code == 404

def test_get_nonexistent_product(client):

    response = client.get(
        "/api/v1/products/999999"
    )

    assert response.status_code == 404

    assert response.json() == {
        "detail": "Product not found"
    }

def test_create_product_without_token(client):

    response = client.post(
        "/api/v1/products/",
        json={
            "name": "Unauthorized Product",
            "description": "Test product",
            "price": 999.00,
            "stock": 10
        }
    )

    assert response.status_code == 401

def test_update_product_without_token(client):

    response = client.put(
        "/api/v1/products/1",
        json={
            "price": 799.00
        }
    )

    assert response.status_code == 401

def test_delete_product_without_token(client):

    response = client.delete(
        "/api/v1/products/1"
    )

    assert response.status_code == 401