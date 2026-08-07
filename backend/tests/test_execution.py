from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi.testclient import TestClient

from api.execute import get_registry_service, get_trust_engine
from main import app


@pytest.fixture
def mock_registry_service():
    mock = MagicMock()
    mock.get_provider_by_id = AsyncMock()
    mock.check_availability = AsyncMock()
    mock.has_capability = AsyncMock()
    mock.get_execution_info = AsyncMock()
    mock.get_execution_metadata = AsyncMock()
    mock.execute_provider = AsyncMock()
    return mock


@pytest.fixture
def mock_trust_engine():
    mock = MagicMock()
    mock.min_execution_threshold = 0.5
    mock.get_provider_trust_score = AsyncMock()
    return mock


@pytest.fixture
def client(mock_registry_service, mock_trust_engine):
    app.dependency_overrides[get_registry_service] = lambda: mock_registry_service
    app.dependency_overrides[get_trust_engine] = lambda: mock_trust_engine
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_execute_success(client, mock_registry_service, mock_trust_engine):
    payload = {
        "provider_id": "prov_100",
        "input_data": {"prompt": "Hello world"},
        "capability": "text-generation"
    }
    execution_result = {
        "provider_id": "prov_100",
        "status": "completed",
        "result": "Hello back!",
        "endpoint": "https://api.provider.ai/v1/execute",
        "wallet": "0x1234567890abcdef1234567890abcdef12345678",
        "price": 0.005,
        "execution_id": "exec_abc123"
    }

    mock_registry_service.execute_provider.return_value = execution_result

    response = client.post("/execute", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "data" in data
    assert data["data"]["provider_id"] == "prov_100"
    assert data["data"]["endpoint"] == "https://api.provider.ai/v1/execute"
    assert data["data"]["wallet"] == "0x1234567890abcdef1234567890abcdef12345678"
    assert data["data"]["price"] == 0.005


def test_execute_prepare_success(client, mock_registry_service):
    payload = {
        "provider_id": "prov_100",
        "capability": "text-generation"
    }
    metadata = {
        "provider": "prov_100",
        "endpoint": "https://api.provider.ai/v1/execute",
        "headers": {"Authorization": "Bearer token123"},
        "price": 0.005,
        "currency": "USD",
        "wallet": "0x1234567890abcdef1234567890abcdef12345678"
    }

    mock_registry_service.get_execution_metadata.return_value = metadata

    response = client.post("/execute/prepare", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Execution metadata prepared successfully"
    assert data["data"]["provider"] == "prov_100"
    assert data["data"]["endpoint"] == "https://api.provider.ai/v1/execute"
    assert data["data"]["wallet"] == "0x1234567890abcdef1234567890abcdef12345678"
    assert data["data"]["price"] == 0.005
    assert data["data"]["currency"] == "USD"
    assert "headers" in data["data"]

    mock_registry_service.get_execution_metadata.assert_called_once_with(
        provider_id="prov_100",
        capability="text-generation"
    )


def test_execute_validate_success(client, mock_registry_service, mock_trust_engine):
    payload = {
        "provider_id": "prov_100",
        "capability": "text-generation"
    }
    provider_info = {
        "id": "prov_100",
        "name": "AI Provider 100",
        "status": "active"
    }
    execution_info = {
        "endpoint": "https://api.provider.ai/v1/execute",
        "wallet": "0x1234567890abcdef1234567890abcdef12345678",
        "price": 0.005,
        "latency": 150
    }

    mock_registry_service.get_provider_by_id.return_value = provider_info
    mock_registry_service.check_availability.return_value = True
    mock_trust_engine.get_provider_trust_score.return_value = 0.95
    mock_registry_service.has_capability.return_value = True
    mock_registry_service.get_execution_info.return_value = execution_info

    response = client.post("/execute/validate", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Provider validated successfully for execution"
    assert data["data"]["provider"] == provider_info
    assert data["data"]["endpoint"] == "https://api.provider.ai/v1/execute"
    assert data["data"]["wallet"] == "0x1234567890abcdef1234567890abcdef12345678"
    assert data["data"]["price"] == 0.005
    assert data["data"]["latency"] == 150
    assert data["data"]["trust_score"] == 0.95

    mock_registry_service.get_provider_by_id.assert_called_once_with("prov_100")
    mock_registry_service.check_availability.assert_called_once_with("prov_100")
    mock_trust_engine.get_provider_trust_score.assert_called_once_with("prov_100")
    mock_registry_service.has_capability.assert_called_once_with("prov_100", "text-generation")
    mock_registry_service.get_execution_info.assert_called_once_with("prov_100")