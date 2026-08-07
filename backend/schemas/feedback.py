"""Feedback Schemas Module for AgentHub AI.

This module defines Pydantic V2 request and response schemas for user feedback
and telemetry tracking, including creation payloads, detailed response models,
and aggregated rating summaries for provider trust scoring.
"""

from typing import Any, Optional

from pydantic import Field, field_validator

from .common import BaseSchema, TimestampSchema, UUIDSchema


class FeedbackBase(BaseSchema):
    """Base schema establishing shared fields for Feedback models."""

    rating: int = Field(
        ...,
        ge=1,
        le=5,
        description="Numerical evaluation rating score constrained between 1 and 5.",
    )
    comment: Optional[str] = Field(
        default=None,
        description="Qualitative textual review, feedback, or execution notes.",
    )
    reviewer: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Wallet address or user identity string of the reviewer.",
    )
    execution_latency: Optional[int] = Field(
        default=None,
        ge=0,
        description="Measured invocation execution latency in milliseconds.",
    )
    execution_success: bool = Field(
        default=True,
        description="Flag indicating whether the provider service execution succeeded.",
    )
    would_recommend: bool = Field(
        default=True,
        description="User recommendation preference flag.",
    )

    @field_validator("rating")
    @classmethod
    def validate_rating_range(cls, value: int) -> int:
        """Validate that the numerical rating is strictly between 1 and 5 inclusive."""
        if not (1 <= value <= 5):
            raise ValueError("Rating must be an integer between 1 and 5 inclusive.")
        return value


class FeedbackCreate(FeedbackBase):
    """Request payload schema for submitting feedback after provider execution."""

    provider_id: str = Field(
        ...,
        description="Foreign Key (UUID) of target Provider entity.",
    )


class FeedbackResponse(UUIDSchema, TimestampSchema, FeedbackBase):
    """Complete response payload representing a Feedback entry with full metadata."""

    provider_id: str = Field(
        ...,
        description="Foreign Key linking feedback to target Provider.",
    )
    positive_feedback: bool = Field(
        default=True,
        description="Computed boolean indicating if rating is positive (rating >= 4).",
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Extensible metadata payload recorded during execution.",
    )
    is_deleted: bool = Field(
        default=False,
        description="Soft deletion status indicator.",
    )


class ProviderRatingSummary(BaseSchema):
    """Aggregated feedback and trust metric summary for a Provider."""

    provider_id: str = Field(
        ...,
        description="Foreign Key (UUID) of target Provider entity.",
    )
    average_rating: float = Field(
        default=5.0,
        ge=1.0,
        le=5.0,
        description="Average feedback rating score across all recorded reviews.",
    )
    trust_score: float = Field(
        default=75.0,
        ge=0.0,
        le=100.0,
        description="Dynamic calculated trust rating score.",
    )
    total_reviews: int = Field(
        default=0,
        ge=0,
        description="Total volume of submitted user feedback records.",
    )
    recommendation_rate: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Proportion of reviewers who would recommend this provider (0.0 to 1.0).",
    )


__all__ = [
    "FeedbackBase",
    "FeedbackCreate",
    "FeedbackResponse",
    "ProviderRatingSummary",
]