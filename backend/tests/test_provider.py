from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi.testclient import TestClient

from api.providers import get_registry_service
from main import app


@pytest.fixture
def mock_registry_service():
    mock = MagicMock()
    mock.get_all_providers = AsyncMock()
    mock.get_provider_by_id = AsyncMock()
    mock.create_provider = AsyncMock()
    mock.update_provider = AsyncMock()
    mock.delete_provider = AsyncMock()
    return mock


@pytest.fixture
def client(mock_registry_service):
    app.dependency_overrides[get_registry_service] = lambda: mock_registry_service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_get_all_providers_success(client, mock_registry_service):
    expected_providers = [
        {"id": "prov_1", "name": "Provider One", "status": "active"},
        {"id": "prov_2", "name": "Provider Two", "status": "active"},
    ]
    mock_registry_service.get_all_providers.return_value = expected_providers

    response = client.get("/providers")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Providers retrieved successfully"
    assert data["data"] == expected_providers
    mock_registry_service.get_all_providers.assert_called_once()


def test_get_provider_by_id_success(client, mock_registry_service):
    provider_id = "prov_1"
    expected_provider = {"id": provider_id, "name": "Provider One", "status": "active"}
    mock_registry_service.get_provider_by_id.return_value = expected_provider

    response = client.get(f"/providers/{provider_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Provider retrieved successfully"
    assert data["data"] == expected_provider
    mock_registry_service.get_provider_by_id.assert_called_once_with(provider_id)


def test_get_provider_by_id_not_found(client, mock_registry_service):
    provider_id = "nonexistent_id"
    mock_registry_service.get_provider_by_id.return_value = None

    response = client.get(f"/providers/{provider_id}")

    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Provider not found"
    mock_registry_service.get_provider_by_id.assert_called_once_with(provider_id)


def test_create_provider_success(client, mock_registry_service):
    payload = {
        "name": "New Provider",
        "description": "AI Service Provider",
        "endpoint": "https://api.provider.ai/v1",
        "capabilities": ["llm", "vision"],
    }
    created_provider = {"id": "prov_123", **payload}
    mock_registry_service.create_provider.return_value = created_provider

    response = client.post("/providers", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Provider created successfully"
    assert data["data"] == created_provider
    mock_registry_service.create_provider.assert_called_once()


def test_update_provider_success(client, mock_registry_service):
    provider_id = "prov_1"
    update_payload = {"name": "Updated Provider Name"}
    updated_provider = {
        "id": provider_id,
        "name": "Updated Provider Name",
        "status": "active",
    }
    mock_registry_service.update_provider.return_value = updated_provider

    response = client.put(f"/providers/{provider_id}", json=update_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Provider updated successfully"
    assert data["data"] == updated_provider
    mock_registry_service.update_provider.assert_called_once()


def test_update_provider_not_found(client, mock_registry_service):
    provider_id = "nonexistent_id"
    update_payload = {"name": "Updated Provider Name"}
    mock_registry_service.update_provider.return_value = None

    response = client.put(f"/providers/{provider_id}", json=update_payload)

    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Provider not found"
    mock_registry_service.update_provider.assert_called_once()


def test_delete_provider_success(client, mock_registry_service):
    provider_id = "prov_1"
    mock_registry_service.delete_provider.return_value = True

    response = client.delete(f"/providers/{provider_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Provider deleted successfully"
    assert data["data"] == {"provider_id": provider_id}
    mock_registry_service.delete_provider.assert_called_once_with(provider_id)


def test_delete_provider_not_found(client, mock_registry_service):
    provider_id = "nonexistent_id"
    mock_registry_service.delete_provider.return_value = False

    response = client.delete(f"/providers/{provider_id}")

    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Provider not found"
    mock_registry_service.delete_provider.assert_called_once_with(provider_id)