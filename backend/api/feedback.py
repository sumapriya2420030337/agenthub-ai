from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from schemas.api_response import ApiResponse
from services.registry import RegistryService
from services.trust_engine import TrustEngine

router = APIRouter(prefix="/feedback", tags=["feedback"])


class FeedbackCreateRequest(BaseModel):
    provider_id: str = Field(..., description="Target provider ID")
    rating: float = Field(..., ge=1.0, le=5.0, description="Rating score from 1.0 to 5.0")
    comment: Optional[str] = Field(default=None, description="Optional textual review or comment")
    user_id: Optional[str] = Field(default=None, description="Identifier of the user submitting feedback")


def get_trust_engine() -> TrustEngine:
    return TrustEngine()


def get_registry_service(
    trust_engine: TrustEngine = Depends(get_trust_engine),
) -> RegistryService:
    return RegistryService(trust_engine=trust_engine)


@router.post("", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    request: FeedbackCreateRequest,
    registry_service: RegistryService = Depends(get_registry_service),
    trust_engine: TrustEngine = Depends(get_trust_engine),
) -> ApiResponse:
    provider = await registry_service.get_provider_by_id(request.provider_id)
    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider '{request.provider_id}' not found",
        )

    feedback = await registry_service.add_feedback(
        provider_id=request.provider_id,
        rating=request.rating,
        comment=request.comment,
        user_id=request.user_id,
    )

    updated_trust_score = await trust_engine.recalculate_trust_score(request.provider_id)

    return ApiResponse(
        success=True,
        message="Feedback submitted and trust score recalculated successfully",
        data={
            "feedback": feedback,
            "updated_trust_score": updated_trust_score,
        },
    )


@router.get("/{provider_id}", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def get_provider_feedback(
    provider_id: str,
    registry_service: RegistryService = Depends(get_registry_service),
) -> ApiResponse:
    provider = await registry_service.get_provider_by_id(provider_id)
    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider '{provider_id}' not found",
        )

    feedback_list = await registry_service.get_feedback_by_provider(provider_id)

    return ApiResponse(
        success=True,
        message="Provider feedback retrieved successfully",
        data={
            "provider_id": provider_id,
            "feedback": feedback_list,
            "total_count": len(feedback_list),
        },
    )


@router.delete("/{feedback_id}", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def delete_feedback(
    feedback_id: str,
    registry_service: RegistryService = Depends(get_registry_service),
    trust_engine: TrustEngine = Depends(get_trust_engine),
) -> ApiResponse:
    feedback = await registry_service.get_feedback_by_id(feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Feedback '{feedback_id}' not found",
        )

    provider_id = feedback.get("provider_id")

    deleted = await registry_service.delete_feedback(feedback_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete feedback '{feedback_id}'",
        )

    updated_trust_score = None
    if provider_id:
        updated_trust_score = await trust_engine.recalculate_trust_score(provider_id)

    return ApiResponse(
        success=True,
        message="Feedback deleted and trust score recalculated successfully",
        data={
            "feedback_id": feedback_id,
            "provider_id": provider_id,
            "updated_trust_score": updated_trust_score,
        },
    )