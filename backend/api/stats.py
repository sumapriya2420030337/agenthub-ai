from fastapi import APIRouter, Depends, HTTPException, status

from schemas.api_response import ApiResponse
from services.registry import RegistryService

router = APIRouter(prefix="/stats", tags=["stats"])


def get_registry_service() -> RegistryService:
    return RegistryService()


@router.get("/dashboard", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def get_dashboard_stats(
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    stats = await registry_service.get_dashboard_stats()
    return ApiResponse(
        success=True,
        message="Dashboard analytics retrieved successfully",
        data=stats,
    )


@router.get("/providers", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def get_provider_stats(
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    stats = await registry_service.get_provider_stats()
    return ApiResponse(
        success=True,
        message="Provider analytics retrieved successfully",
        data=stats,
    )


@router.get("/capabilities", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def get_capability_stats(
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    stats = await registry_service.get_capability_stats()
    return ApiResponse(
        success=True,
        message="Capability analytics retrieved successfully",
        data=stats,
    )


@router.get("/trust", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def get_trust_stats(
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    stats = await registry_service.get_trust_stats()
    return ApiResponse(
        success=True,
        message="Trust score analytics retrieved successfully",
        data=stats,
    )