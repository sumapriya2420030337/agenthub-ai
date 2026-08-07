from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi.testclient import TestClient

from api.broker import get_capability_search_engine, get_registry_service, get_trust_engine
from main import app


@pytest.fixture
def mock_registry_service():
    mock = MagicMock()
    mock.search_by_capability = AsyncMock()
    mock.get_provider_profile = AsyncMock()
    mock.get_provider_manifest = AsyncMock()
    return mock


@pytest.fixture
def mock_capability_search_engine():
    mock = MagicMock()
    mock.rank_results = AsyncMock()
    return mock


@pytest.fixture
def mock_trust_engine():
    mock = MagicMock()
    mock.top_trusted_providers = AsyncMock()
    return mock


@pytest.fixture
def client(mock_registry_service, mock_capability_search_engine, mock_trust_engine):
    app.dependency_overrides[get_registry_service] = lambda: mock_registry_service
    app.dependency_overrides[get_capability_search_engine] = lambda: mock_capability_search_engine
    app.dependency_overrides[get_trust_engine] = lambda: mock_trust_engine
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_broker_discover_success(
    client, mock_registry_service, mock_capability_search_engine, mock_trust_engine
):
    request_payload = {
        "task": "Summarize legal documents",
        "input_type": "text/pdf",
        "output_type": "text/markdown",
        "language": "en",
        "budget": 0.05,
        "streaming": False,
        "priority": "high",
    }

    raw_providers = [
        {"id": "prov_1", "name": "Provider 1", "trust_score": 0.95},
        {"id": "prov_2", "name": "Provider 2", "trust_score": 0.88},
    ]
    ranked_providers = [
        {"id": "prov_1", "name": "Provider 1", "trust_score": 0.95},
        {"id": "prov_2", "name": "Provider 2", "trust_score": 0.88},
    ]
    trusted_providers = [
        {"id": "prov_1", "name": "Provider 1", "trust_score": 0.95},
        {"id": "prov_2", "name": "Provider 2", "trust_score": 0.88},
    ]

    mock_registry_service.search_by_capability.return_value = raw_providers
    mock_capability_search_engine.rank_results.return_value = ranked_providers
    mock_trust_engine.top_trusted_providers.return_value = trusted_providers

    response = client.post("/broker/discover", json=request_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Ranked providers discovered successfully"
    assert "data" in data
    assert "providers" in data["data"]
    assert len(data["data"]["providers"]) == 2
    assert data["data"]["providers"][0]["trust_score"] > data["data"]["providers"][1]["trust_score"]

    mock_registry_service.search_by_capability.assert_called_once_with(
        task="Summarize legal documents",
        input_type="text/pdf",
        output_type="text/markdown",
        language="en",
        budget=0.05,
        streaming=False,
        priority="high",
    )
    mock_capability_search_engine.rank_results.assert_called_once_with(
        providers=raw_providers,
        task="Summarize legal documents",
        priority="high",
    )
    mock_trust_engine.top_trusted_providers.assert_called_once_with(
        providers=ranked_providers,
        min_trust_score=0.0,
    )


def test_broker_select_provider_success(
    client, mock_registry_service, mock_capability_search_engine, mock_trust_engine
):
    request_payload = {
        "task": "Translate document",
        "input_type": "text/plain",
        "output_type": "text/plain",
        "language": "es",
        "budget": 0.02,
        "streaming": False,
        "priority": "normal",
    }

    selected_provider = {
        "id": "prov_1",
        "name": "Optimal Provider",
        "trust_score": 0.98,
        "endpoint": "https://api.provider.ai/v1/translate",
    }

    mock_registry_service.search_by_capability.return_value = [selected_provider]
    mock_capability_search_engine.rank_results.return_value = [selected_provider]
    mock_trust_engine.top_trusted_providers.return_value = [selected_provider]

    response = client.post("/broker/select", json=request_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "data" in data
    assert data["data"]["id"] == "prov_1"
    assert data["data"]["trust_score"] == 0.98


def test_broker_get_provider_profile_success(client, mock_registry_service):
    provider_id = "prov_100"
    expected_profile = {
        "id": provider_id,
        "name": "Enterprise AI Provider",
        "capabilities": ["classification", "summarization"],
        "trust_score": 0.96,
        "status": "active",
    }

    mock_registry_service.get_provider_profile.return_value = expected_profile

    response = client.get(f"/broker/provider/{provider_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Provider profile retrieved successfully"
    assert data["data"] == expected_profile
    mock_registry_service.get_provider_profile.assert_called_once_with(provider_id)


def test_broker_get_provider_profile_not_found(client, mock_registry_service):
    provider_id = "nonexistent_prov"
    mock_registry_service.get_provider_profile.return_value = None

    response = client.get(f"/broker/provider/{provider_id}")

    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == f"Provider with ID '{provider_id}' not found"
    mock_registry_service.get_provider_profile.assert_called_once_with(provider_id)