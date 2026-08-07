"""Generic Response Schemas Module for AgentHub AI.

This module defines generic API response wrappers using Pydantic V2 generics,
ensuring consistent envelope formatting across single items, paginated collections,
and structured error payloads.
"""

from datetime import datetime, timezone
from typing import Generic, Optional, TypeVar

from pydantic import Field

from .common import BaseSchema, PaginationResponse


def _utc_now() -> datetime:
    """Return current timezone-aware UTC datetime for response metadata.

    Returns:
        datetime: Current timestamp in UTC.
    """
    return datetime.now(timezone.utc)


T = TypeVar("T")


class ApiResponse(BaseSchema, Generic[T]):
    """Standardized single-item API response envelope wrapper.

    Generic Attributes:
        success (bool): Execution status indicator.
        message (str): Operational or informational response message.
        data (Optional[T]): Typed response payload body.
        timestamp (datetime): UTC timestamp when response was generated.
    """

    success: bool = Field(
        default=True,
        description="Execution status indicator.",
    )
    message: str = Field(
        default="Operation completed successfully.",
        description="Human-readable response message.",
    )
    data: Optional[T] = Field(
        default=None,
        description="Typed response payload.",
    )
    timestamp: datetime = Field(
        default_factory=_utc_now,
        description="UTC response generation timestamp.",
    )


class ErrorResponse(BaseSchema):
    """Standardized error response payload envelope."""

    error: str = Field(
        ...,
        description="High-level summary error category or exception name.",
    )
    details: Optional[str] = Field(
        default=None,
        description="Detailed diagnostic error explanation or stack trace summary.",
    )
    timestamp: datetime = Field(
        default_factory=_utc_now,
        description="UTC error generation timestamp.",
    )


class PaginatedResponse(BaseSchema, Generic[T]):
    """Standardized paginated list response envelope wrapper.

    Generic Attributes:
        items (list[T]): List of typed record items for the requested page.
        pagination (PaginationResponse): Page size, offset, and total count metadata.
    """

    items: list[T] = Field(
        default_factory=list,
        description="List of typed record items for current page.",
    )
    pagination: PaginationResponse = Field(
        ...,
        description="Pagination metadata details.",
    )


__all__ = [
    "ApiResponse",
    "ErrorResponse",
    "PaginatedResponse",
]
from typing import Any

from pydantic import Field

from schemas.common import BaseSchema


class APIResponse(BaseSchema):
    success: bool = Field(..., description="Request status")
    message: str = Field(..., description="Response message")
    data: Any = Field(default=None, description="Response payload")
    timestamp: str = Field(..., description="UTC timestamp")
