from fastapi import APIRouter, Depends, HTTPException, status

from schemas.api_response import ApiResponse
from schemas.provider import ProviderCreate, ProviderUpdate
from services.registry import RegistryService
from services.trust_engine import TrustEngine

router = APIRouter(prefix="/providers", tags=["providers"])


def get_trust_engine() -> TrustEngine:
    return TrustEngine()


def get_registry_service(
    trust_engine: TrustEngine = Depends(get_trust_engine),
) -> RegistryService:
    return RegistryService(trust_engine=trust_engine)


@router.get("", response_model=ApiResponse)
async def get_providers(
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    providers = await registry_service.get_all_providers()
    return ApiResponse(
        success=True,
        message="Providers retrieved successfully",
        data=providers,
    )


@router.get("/{provider_id}", response_model=ApiResponse)
async def get_provider(
    provider_id: str,
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    provider = await registry_service.get_provider_by_id(provider_id)
    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Provider not found"
        )
    return ApiResponse(
        success=True,
        message="Provider retrieved successfully",
        data=provider,
    )


@router.post("", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
async def create_provider(
    provider_data: ProviderCreate,
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    provider = await registry_service.create_provider(provider_data)
    return ApiResponse(
        success=True,
        message="Provider created successfully",
        data=provider,
    )


@router.put("/{provider_id}", response_model=ApiResponse)
async def update_provider(
    provider_id: str,
    provider_data: ProviderUpdate,
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    updated_provider = await registry_service.update_provider(
        provider_id, provider_data
    )
    if not updated_provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Provider not found"
        )
    return ApiResponse(
        success=True,
        message="Provider updated successfully",
        data=updated_provider,
    )


@router.delete("/{provider_id}", response_model=ApiResponse)
async def delete_provider(
    provider_id: str,
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    deleted = await registry_service.delete_provider(provider_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Provider not found"
        )
    return ApiResponse(
        success=True,
        message="Provider deleted successfully",
        data={"provider_id": provider_id},
    )