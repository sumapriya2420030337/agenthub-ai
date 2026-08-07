from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from schemas.api_response import ApiResponse
from services.registry import RegistryService
from services.trust_engine import TrustEngine

router = APIRouter(prefix="/execute", tags=["execute"])


class ValidateProviderRequest(BaseModel):
    provider_id: str = Field(..., description="Unique identifier of the provider to validate")
    capability: Optional[str] = Field(default=None, description="Optional specific capability to check")


class PrepareExecutionRequest(BaseModel):
    provider_id: str = Field(..., description="Unique identifier of the provider")
    capability: Optional[str] = Field(default=None, description="Capability intended for execution")


def get_trust_engine() -> TrustEngine:
    return TrustEngine()


def get_registry_service(
    trust_engine: TrustEngine = Depends(get_trust_engine),
) -> RegistryService:
    return RegistryService(trust_engine=trust_engine)


@router.post("/validate", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def validate_provider(
    request: ValidateProviderRequest,
    registry_service: RegistryService = Depends(get_registry_service),
    trust_engine: TrustEngine = Depends(get_trust_engine),
) -> ApiResponse:
    provider = await registry_service.get_provider_by_id(request.provider_id)
    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider '{request.provider_id}' not found",
        )

    is_available = await registry_service.check_availability(request.provider_id)
    if not is_available:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Provider '{request.provider_id}' is currently unavailable",
        )

    trust_score = await trust_engine.get_provider_trust_score(request.provider_id)
    if trust_score is None or trust_score < trust_engine.min_execution_threshold:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Provider '{request.provider_id}' failed trust score verification",
        )

    if request.capability:
        has_capability = await registry_service.has_capability(
            request.provider_id, request.capability
        )
        if not has_capability:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Provider '{request.provider_id}' does not support requested capability '{request.capability}'",
            )

    execution_details = await registry_service.get_execution_info(request.provider_id)

    return ApiResponse(
        success=True,
        message="Provider validated successfully for execution",
        data={
            "provider": provider,
            "endpoint": execution_details.get("endpoint"),
            "wallet": execution_details.get("wallet"),
            "price": execution_details.get("price"),
            "latency": execution_details.get("latency"),
            "trust_score": trust_score,
        },
    )


@router.post("/prepare", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def prepare_execution(
    request: PrepareExecutionRequest,
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    metadata = await registry_service.get_execution_metadata(
        provider_id=request.provider_id,
        capability=request.capability,
    )
    if not metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unable to generate execution metadata for provider '{request.provider_id}'",
        )

    return ApiResponse(
        success=True,
        message="Execution metadata prepared successfully",
        data={
            "provider": metadata.get("provider"),
            "endpoint": metadata.get("endpoint"),
            "headers": metadata.get("headers", {}),
            "price": metadata.get("price"),
            "currency": metadata.get("currency", "USD"),
            "wallet": metadata.get("wallet"),
        },
    )
from fastapi import APIRouter, HTTPException

from schemas.execute import ExecuteRequest
from services.execution_service import ExecutionService
from utils.helpers import success_response

router = APIRouter(
    prefix="/execute",
    tags=["Execution"],
)

execution_service = ExecutionService()


@router.post("")
async def execute(request: ExecuteRequest):
    try:
        result = await execution_service.execute(
            provider_type=request.provider_type,
            user_request=request.user_request,
            payload=request.payload,
        )

        return success_response(
            data=result,
            message="Execution completed successfully",
        )

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=str(e),
        )
