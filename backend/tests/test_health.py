def test_health_endpoint_returns_service_status(client) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "Manufacturing QC API",
        "environment": "local",
        "version": "0.1.0",
    }


def test_ready_endpoint_returns_ready_status(client) -> None:
    response = client.get("/api/v1/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
