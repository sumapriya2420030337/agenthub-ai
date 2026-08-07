from fastapi import APIRouter, Depends, HTTPException, status

from schemas.api_response import ApiResponse
from schemas.registry import DiscoverRequest, SearchRequest
from services.capability_search import CapabilitySearchEngine
from services.registry import RegistryService

router = APIRouter(prefix="/registry", tags=["registry"])


def get_capability_search_engine() -> CapabilitySearchEngine:
    return CapabilitySearchEngine()


def get_registry_service(
    search_engine: CapabilitySearchEngine = Depends(get_capability_search_engine),
) -> RegistryService:
    return RegistryService(search_engine=search_engine)


@router.post("/search", response_model=ApiResponse)
async def search_registry(
    request: SearchRequest,
    search_engine: CapabilitySearchEngine = Depends(get_capability_search_engine),
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    search_results = await search_engine.search_capabilities(request)
    matching_providers = await registry_service.get_matching_providers(search_results)
    capability_graph = await search_engine.build_capability_graph(search_results)
    manifest = await registry_service.generate_manifest(matching_providers)

    return ApiResponse(
        success=True,
        message="Registry search completed successfully",
        data={
            "matching_providers": matching_providers,
            "capability_graph": capability_graph,
            "manifest": manifest,
        },
    )


@router.post("/discover", response_model=ApiResponse)
async def discover_capabilities(
    request: DiscoverRequest,
    registry_service: RegistryService = Depends(get_registry_service),
    search_engine: CapabilitySearchEngine = Depends(get_capability_search_engine),
) -> ApiResponse:
    discovery_result = await registry_service.discover_capabilities(request)
    matching_providers = discovery_result.get("matching_providers", [])
    capability_graph = await search_engine.get_capability_graph_for_discovery(
        discovery_result
    )
    manifest = await registry_service.generate_manifest(matching_providers)

    return ApiResponse(
        success=True,
        message="Capabilities discovered successfully",
        data={
            "matching_providers": matching_providers,
            "capability_graph": capability_graph,
            "manifest": manifest,
        },
    )


@router.get("/dashboard", response_model=ApiResponse)
async def get_dashboard(
    registry_service: RegistryService = Depends(get_registry_service),
    search_engine: CapabilitySearchEngine = Depends(get_capability_search_engine),
) -> ApiResponse:
    matching_providers = await registry_service.get_all_active_providers()
    capability_graph = await search_engine.get_full_capability_graph()
    manifest = await registry_service.get_system_manifest()

    return ApiResponse(
        success=True,
        message="Registry dashboard data retrieved successfully",
        data={
            "matching_providers": matching_providers,
            "capability_graph": capability_graph,
            "manifest": manifest,
        },
    )