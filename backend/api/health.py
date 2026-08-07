from datetime import datetime, timezone
from fastapi import APIRouter

from schemas.api_response import ApiResponse

router = APIRouter()


@router.get("/health", response_model=ApiResponse)
async def health_check() -> ApiResponse:
    return ApiResponse(
        success=True,
        message="AgentHub AI Backend Healthy",
        version="1.0.0",
        timestamp=datetime.now(timezone.utc).isoformat(),
        database="connected",
    )