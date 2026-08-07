from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi.testclient import TestClient

from api.registry import get_registry_service, get_capability_search_engine
from main import app


@pytest.fixture
def mock_registry_service():
    mock = MagicMock()
    mock.register_provider = AsyncMock()
    mock.search_by_capability = AsyncMock()
    mock.get_all_providers = AsyncMock()
    mock.get_provider_by_id = AsyncMock()
    return mock


@pytest.fixture
def mock_capability_search_engine():
    mock = MagicMock()
    mock.search_capabilities = AsyncMock()
    return mock


@pytest.fixture
def client(mock_registry_service, mock_capability_search_engine):
    app.dependency_overrides[get_registry_service] = lambda: mock_registry_service
    app.dependency_overrides[get_capability_search_engine] = lambda: mock_capability_search_engine
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_register_provider_success(client, mock_registry_service):
    payload = {
        "name": "Test AI Provider",
        "description": "Provider offering text generation",
        "endpoint": "https://api.provider.com/v1",
        "capabilities": ["text-generation", "summarization"]
    }
    expected_response_data = {
        "id": "prov_123",
        "name": "Test AI Provider",
        "description": "Provider offering text generation",
        "endpoint": "https://api.provider.com/v1",
        "capabilities": ["text-generation", "summarization"],
        "status": "active"
    }
    mock_registry_service.register_provider.return_value = expected_response_data

    response = client.post("/registry/register", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert "data" in data
    assert data["data"]["id"] == "prov_123"
    mock_registry_service.register_provider.assert_called_once()


def test_search_registry_success(client, mock_registry_service, mock_capability_search_engine):
    search_payload = {
        "capability": "text-generation",
        "min_score": 0.8
    }
    mock_search_results = ["cap_1", "cap_2"]
    mock_matching_providers = [
        {"id": "prov_1", "name": "Provider 1", "capabilities": ["text-generation"]}
    ]

    mock_capability_search_engine.search_capabilities.return_value = mock_search_results
    mock_registry_service.search_by_capability.return_value = mock_matching_providers

    response = client.post("/registry/search", json=search_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "data" in data
    assert "matching_providers" in data["data"]
    mock_registry_service.search_by_capability.assert_called_once()


def test_get_registry_providers_success(client, mock_registry_service):
    expected_providers = [
        {"id": "prov_1", "name": "Provider One"},
        {"id": "prov_2", "name": "Provider Two"}
    ]
    mock_registry_service.get_all_providers.return_value = expected_providers

    response = client.get("/registry/providers")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"] == expected_providers
    mock_registry_service.get_all_providers.assert_called_once()


def test_get_registry_provider_by_id_success(client, mock_registry_service):
    provider_id = "prov_1"
    expected_provider = {"id": provider_id, "name": "Provider One", "status": "active"}
    mock_registry_service.get_provider_by_id.return_value = expected_provider

    response = client.get(f"/registry/provider/{provider_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"] == expected_provider
    mock_registry_service.get_provider_by_id.assert_called_once_with(provider_id)


def test_get_registry_provider_by_id_not_found(client, mock_registry_service):
    provider_id = "nonexistent_prov"
    mock_registry_service.get_provider_by_id.return_value = None

    response = client.get(f"/registry/provider/{provider_id}")

    assert response.status_code == 404
    data = response.json()
    assert data["success"] is False or "detail" in data
    mock_registry_service.get_provider_by_id.assert_called_once_with(provider_id)