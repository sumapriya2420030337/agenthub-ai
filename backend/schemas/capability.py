"""Capability Schemas Module for AgentHub AI.

This module defines Pydantic V2 request and response schemas for capability management,
including capability creation, updating, detailed serialization, and lightweight summary views.
"""

from typing import Optional

from pydantic import Field, field_validator

from .common import BaseSchema, TimestampSchema, UUIDSchema


class CapabilityBase(BaseSchema):
    """Base schema establishing shared fields for Capability models."""

    capability_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Standardized capability identifier (e.g., translation, ocr).",
    )
    category: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="High-level domain category (e.g., Document, Vision, Language).",
    )
    description: Optional[str] = Field(
        default=None,
        description="Detailed textual specification of capability features.",
    )
    input_types: list[str] = Field(
        default_factory=list,
        description="Supported input MIME or format types (e.g., ['pdf', 'text']).",
    )
    output_types: list[str] = Field(
        default_factory=list,
        description="Supported output MIME or format types (e.g., ['text', 'json']).",
    )
    supported_languages: list[str] = Field(
        default_factory=list,
        description="List of supported natural or programming languages.",
    )
    max_request_size_mb: int = Field(
        default=10,
        ge=1,
        description="Maximum payload size allowed for execution requests in MB.",
    )
    streaming_supported: bool = Field(
        default=False,
        description="Flag indicating whether response streaming is supported.",
    )
    batch_supported: bool = Field(
        default=False,
        description="Flag indicating whether batch execution is supported.",
    )
    price_modifier: float = Field(
        default=1.0,
        ge=0.0,
        description="Execution cost multiplier applied over provider base price.",
    )

    @field_validator("capability_name", "category")
    @classmethod
    def validate_non_empty_strings(cls, value: str) -> str:
        """Ensure required string fields contain non-whitespace characters."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("String field must not be blank or empty whitespace.")
        return stripped


class CapabilityCreate(CapabilityBase):
    """Request payload schema for adding a capability to a Provider."""

    provider_id: str = Field(
        ...,
        description="Foreign Key (UUID) of parent Provider entity.",
    )


class CapabilityUpdate(BaseSchema):
    """Request payload schema for updating an existing Capability.

    All fields are optional to support partial updates (PATCH).
    """

    capability_name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Updated capability identifier.",
    )
    category: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Updated domain category.",
    )
    description: Optional[str] = Field(
        default=None,
        description="Updated textual specification.",
    )
    input_types: Optional[list[str]] = Field(
        default=None,
        description="Updated list of supported input formats.",
    )
    output_types: Optional[list[str]] = Field(
        default=None,
        description="Updated list of supported output formats.",
    )
    supported_languages: Optional[list[str]] = Field(
        default=None,
        description="Updated list of supported languages.",
    )
    max_request_size_mb: Optional[int] = Field(
        default=None,
        ge=1,
        description="Updated maximum payload size in MB.",
    )
    streaming_supported: Optional[bool] = Field(
        default=None,
        description="Updated streaming support status.",
    )
    batch_supported: Optional[bool] = Field(
        default=None,
        description="Updated batch support status.",
    )
    price_modifier: Optional[float] = Field(
        default=None,
        ge=0.0,
        description="Updated price execution modifier.",
    )

    @field_validator("capability_name", "category")
    @classmethod
    def validate_optional_non_empty_strings(cls, value: Optional[str]) -> Optional[str]:
        """Ensure optional string fields contain non-whitespace characters if provided."""
        if value is not None:
            stripped = value.strip()
            if not stripped:
                raise ValueError("String field must not be blank or empty whitespace.")
            return stripped
        return value


class CapabilityResponse(UUIDSchema, TimestampSchema, CapabilityBase):
    """Complete response payload representing a Capability with full attributes and identifiers."""

    provider_id: str = Field(
        ...,
        description="Foreign Key linking capability to parent Provider.",
    )
    supports_streaming: bool = Field(
        default=False,
        description="Computed property indicating streaming capability.",
    )
    supports_batch: bool = Field(
        default=False,
        description="Computed property indicating batch processing capability.",
    )
    is_deleted: bool = Field(
        default=False,
        description="Soft deletion status indicator.",
    )


class CapabilitySummary(UUIDSchema):
    """Lightweight capability representation for quick listings and broker discovery previews."""

    capability_name: str = Field(
        ...,
        description="Standardized capability identifier.",
    )
    category: str = Field(
        ...,
        description="Domain category.",
    )
    provider_name: Optional[str] = Field(
        default=None,
        description="Human-readable name of the parent provider if joined.",
    )
    price_modifier: float = Field(
        ...,
        description="Price multiplier applied over base provider rate.",
    )


__all__ = [
    "CapabilityBase",
    "CapabilityCreate",
    "CapabilityResponse",
    "CapabilitySummary",
    "CapabilityUpdate",
]