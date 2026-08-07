from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from schemas.api_response import ApiResponse
from services.capability_search import CapabilitySearchEngine
from services.registry import RegistryService
from services.trust_engine import TrustEngine

router = APIRouter(prefix="/broker", tags=["broker"])


class DiscoverTaskRequest(BaseModel):
    task: str = Field(..., min_length=1, description="Description or type of task to perform")
    input_type: str = Field(..., description="Expected input data format/type")
    output_type: str = Field(..., description="Expected output data format/type")
    language: str = Field(default="en", description="Target language ISO code")
    budget: Optional[float] = Field(default=None, ge=0.0, description="Maximum budget allocated")
    streaming: bool = Field(default=False, description="Whether streaming response is required")
    priority: str = Field(default="normal", description="Execution priority (e.g., low, normal, high)")


def get_trust_engine() -> TrustEngine:
    return TrustEngine()


def get_capability_search_engine() -> CapabilitySearchEngine:
    return CapabilitySearchEngine()


def get_registry_service(
    trust_engine: TrustEngine = Depends(get_trust_engine),
    search_engine: CapabilitySearchEngine = Depends(get_capability_search_engine),
) -> RegistryService:
    return RegistryService(trust_engine=trust_engine, search_engine=search_engine)


@router.post("/discover", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def discover_providers(
    request: DiscoverTaskRequest,
    registry_service: RegistryService = Depends(get_registry_service),
    search_engine: CapabilitySearchEngine = Depends(get_capability_search_engine),
    trust_engine: TrustEngine = Depends(get_trust_engine),
) -> ApiResponse:
    candidate_providers = await registry_service.search_by_capability(
        task=request.task,
        input_type=request.input_type,
        output_type=request.output_type,
        language=request.language,
        budget=request.budget,
        streaming=request.streaming,
        priority=request.priority,
    )

    ranked_results = await search_engine.rank_results(
        providers=candidate_providers,
        task=request.task,
        priority=request.priority,
    )

    top_providers = await trust_engine.top_trusted_providers(
        providers=ranked_results,
        min_trust_score=0.0,
    )

    return ApiResponse(
        success=True,
        message="Ranked providers discovered successfully",
        data={
            "providers": top_providers,
            "total_count": len(top_providers),
        },
    )


@router.get("/provider/{provider_id}", response_model=ApiResponse)
async def get_provider_profile(
    provider_id: str,
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    profile = await registry_service.get_provider_profile(provider_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider with ID '{provider_id}' not found",
        )

    return ApiResponse(
        success=True,
        message="Provider profile retrieved successfully",
        data=profile,
    )


@router.get("/manifest/{provider_id}", response_model=ApiResponse)
async def get_provider_manifest(
    provider_id: str,
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    manifest = await registry_service.get_provider_manifest(provider_id)
    if not manifest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manifest for provider ID '{provider_id}' not found",
        )

    return ApiResponse(
        success=True,
        message="Provider manifest retrieved successfully",
        data=manifest,
    )
from fastapi import APIRouter, HTTPException

from broker.broker import Broker
from schemas.broker import BrokerRequest
from utils.helpers import success_response

router = APIRouter(
    prefix="/broker",
    tags=["Broker"],
)

broker = Broker()


@router.post("")
async def recommend(request: BrokerRequest):
    try:
        result = await broker.recommend(request.user_request)

        return success_response(
            data=result,
            message="Provider recommendation generated successfully",
        )

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=str(e),
        )
