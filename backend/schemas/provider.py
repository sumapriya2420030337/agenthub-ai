"""Provider Schemas Module for AgentHub AI.

This module defines Pydantic V2 request and response schemas for Provider management,
including creation, updating, search/filtering, detailed serialization, and
lightweight marketplace summary views.
"""

from decimal import Decimal
from typing import Optional

from pydantic import Field, field_validator

from .common import BaseSchema, PaginationRequest, TimestampSchema, UUIDSchema


class ProviderBase(BaseSchema):
    """Base schema establishing shared fields for Provider models."""

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Unique human-readable identifier for the provider.",
    )
    description: Optional[str] = Field(
        default=None,
        description="Detailed textual summary of provider capabilities.",
    )
    provider_type: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Category of execution engine (e.g., gemini, groq, openai, local, custom).",
    )
    endpoint: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Unique operational API endpoint URL for service routing.",
    )
    wallet_address: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Algorand or Web3 public wallet address for settlement.",
    )
    price: Decimal = Field(
        default=Decimal("0.0000"),
        ge=Decimal("0.0000"),
        description="Unit execution price per invocation.",
    )
    currency: str = Field(
        default="ALGO",
        max_length=10,
        description="Ticker symbol for pricing settlement.",
    )
    latency_ms: Optional[int] = Field(
        default=None,
        ge=0,
        description="Average recorded response latency in milliseconds.",
    )
    availability: bool = Field(
        default=True,
        description="Operational state flag indicating active availability.",
    )
    version: str = Field(
        default="1.0",
        max_length=20,
        description="Semantic version string of the published provider interface.",
    )

    @field_validator("name", "provider_type", "endpoint")
    @classmethod
    def validate_non_empty_strings(cls, value: str) -> str:
        """Ensure string fields contain non-whitespace characters."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("String field must not be blank or empty whitespace.")
        return stripped


class ProviderCreate(ProviderBase):
    """Request payload schema for registering a new Provider."""

    pass


class ProviderUpdate(BaseSchema):
    """Request payload schema for updating an existing Provider.

    All fields are optional to support partial updates (PATCH).
    """

    name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Updated provider name.",
    )
    description: Optional[str] = Field(
        default=None,
        description="Updated provider description.",
    )
    provider_type: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=50,
        description="Updated provider type.",
    )
    endpoint: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Updated service endpoint URL.",
    )
    wallet_address: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Updated wallet address.",
    )
    price: Optional[Decimal] = Field(
        default=None,
        ge=Decimal("0.0000"),
        description="Updated execution price.",
    )
    currency: Optional[str] = Field(
        default=None,
        max_length=10,
        description="Updated settlement currency ticker.",
    )
    latency_ms: Optional[int] = Field(
        default=None,
        ge=0,
        description="Updated average response latency in milliseconds.",
    )
    availability: Optional[bool] = Field(
        default=None,
        description="Updated availability state.",
    )
    version: Optional[str] = Field(
        default=None,
        max_length=20,
        description="Updated semantic version string.",
    )

    @field_validator("name", "provider_type", "endpoint")
    @classmethod
    def validate_optional_non_empty_strings(cls, value: Optional[str]) -> Optional[str]:
        """Ensure provided string fields contain non-whitespace characters."""
        if value is not None:
            stripped = value.strip()
            if not stripped:
                raise ValueError("String field must not be blank or empty whitespace.")
            return stripped
        return value


class ProviderResponse(UUIDSchema, TimestampSchema, ProviderBase):
    """Complete response payload representing a Provider with full metrics and identifiers."""

    trust_score: float = Field(
        default=75.0,
        ge=0.0,
        le=100.0,
        description="Dynamic calculated trust rating.",
    )
    total_requests: int = Field(
        default=0,
        ge=0,
        description="Cumulative volume of processed service requests.",
    )
    successful_requests: int = Field(
        default=0,
        ge=0,
        description="Cumulative volume of successfully executed requests.",
    )
    success_rate: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Calculated execution success rate ratio (0.0 to 1.0).",
    )
    average_rating: float = Field(
        default=5.0,
        ge=1.0,
        le=5.0,
        description="Average user feedback rating score.",
    )
    status: str = Field(
        default="ONLINE",
        description="Operational status indicator ('ONLINE' or 'OFFLINE').",
    )
    is_deleted: bool = Field(
        default=False,
        description="Soft deletion status indicator.",
    )


class ProviderSummary(UUIDSchema):
    """Lightweight provider card representation for marketplace lists and search previews."""

    name: str = Field(
        ...,
        description="Provider human-readable name.",
    )
    provider_type: str = Field(
        ...,
        description="Category of execution engine.",
    )
    price: Decimal = Field(
        ...,
        description="Unit execution price.",
    )
    currency: str = Field(
        default="ALGO",
        description="Settlement currency ticker.",
    )
    trust_score: float = Field(
        ...,
        description="Calculated trust rating.",
    )
    latency_ms: Optional[int] = Field(
        default=None,
        description="Average response latency in milliseconds.",
    )
    availability: bool = Field(
        ...,
        description="Current operational availability flag.",
    )
    status: str = Field(
        ...,
        description="Operational status ('ONLINE' | 'OFFLINE').",
    )
    average_rating: float = Field(
        ...,
        description="Average user feedback rating score.",
    )


class ProviderSearchRequest(PaginationRequest):
    """Filter criteria schema for querying and discovering providers in the registry."""

    name: Optional[str] = Field(
        default=None,
        description="Case-insensitive substring filter for provider name.",
    )
    provider_type: Optional[str] = Field(
        default=None,
        description="Filter by specific provider execution type.",
    )
    capability: Optional[str] = Field(
        default=None,
        description="Filter by supported capability name (e.g. translation, ocr).",
    )
    category: Optional[str] = Field(
        default=None,
        description="Filter by functional domain category (e.g. Document, Vision).",
    )
    max_price: Optional[Decimal] = Field(
        default=None,
        ge=Decimal("0.0000"),
        description="Maximum acceptable unit execution price.",
    )
    min_trust_score: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=100.0,
        description="Minimum acceptable trust rating.",
    )
    available_only: bool = Field(
        default=True,
        description="Restrict results to operational and available providers.",
    )


__all__ = [
    "ProviderBase",
    "ProviderCreate",
    "ProviderResponse",
    "ProviderSearchRequest",
    "ProviderSummary",
    "ProviderUpdate",
]