def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy"
    }


def test_database_health_endpoint(client):
    response = client.get("/health/db")

    assert response.status_code == 200

    assert response.json() == {
        "application": "healthy",
        "database": "connected"
    }