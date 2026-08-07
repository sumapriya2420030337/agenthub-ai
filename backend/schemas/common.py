"""Common Schemas Module for AgentHub AI.

This module defines core, reusable Pydantic V2 base models and response contracts
used across the capability registry request/response lifecycle.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BaseSchema(BaseModel):
    """Base Pydantic schema configuring default model behaviors for AgentHub AI."""

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        extra="ignore",
    )


class UUIDSchema(BaseSchema):
    """Schema mixin providing a standardized string-based UUID primary key field."""

    id: str = Field(
        ...,
        description="Universally Unique Identifier (UUIDv4) string.",
    )


class TimestampSchema(BaseSchema):
    """Schema mixin providing timezone-aware lifecycle timestamps."""

    created_at: datetime = Field(
        ...,
        description="UTC creation timestamp.",
    )
    updated_at: datetime = Field(
        ...,
        description="UTC last modification timestamp.",
    )


class PaginationRequest(BaseSchema):
    """Standardized request query parameters for paginated endpoints."""

    page: int = Field(
        default=1,
        ge=1,
        description="Target page number (1-indexed).",
    )
    size: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Number of records per page (max 100).",
    )


class PaginationResponse(BaseSchema):
    """Standardized metadata payload for paginated collection responses."""

    page: int = Field(
        ...,
        ge=1,
        description="Current page number.",
    )
    size: int = Field(
        ...,
        ge=1,
        description="Number of items per page.",
    )
    total: int = Field(
        ...,
        ge=0,
        description="Total count of matching records across all pages.",
    )
    pages: int = Field(
        ...,
        ge=0,
        description="Total calculated page count.",
    )


class MessageResponse(BaseSchema):
    """Generic status and message response payload."""

    success: bool = Field(
        default=True,
        description="Execution status indicator.",
    )
    message: str = Field(
        ...,
        description="Human-readable informational or operational message.",
    )


__all__ = [
    "BaseSchema",
    "MessageResponse",
    "PaginationRequest",
    "PaginationResponse",
    "TimestampSchema",
    "UUIDSchema",
]
from typing import Any

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )


class MessageResponse(BaseSchema):
    message: str


class ErrorResponse(BaseSchema):
    success: bool = False
    message: str
    error: str | None = None


class HealthResponse(BaseSchema):
    status: str
    version: str


class TimestampMixin(BaseSchema):
    timestamp: str


class DataResponse(BaseSchema):
    success: bool = True
    message: str
    data: Any = None
    timestamp: str
