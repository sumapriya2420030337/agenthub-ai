from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_check_success():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data.get("success") is True
    assert "message" in data or "service" in data or "service_name" in data
    assert "version" in data
    assert "timestamp" in data
    assert "uptime" in data or "database" in data