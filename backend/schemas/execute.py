"""Execution Schemas Module for AgentHub AI.

This module defines Pydantic V2 request and response schemas for service invocation
and execution payloads, including request correlation tracing and optional Web3/Algorand
settlement metadata fields.
"""

from typing import Any, Optional

from pydantic import Field, field_validator

from .common import BaseSchema


class ExecuteRequest(BaseSchema):
    """Request payload schema for triggering a service execution against a Provider."""

    provider_id: str = Field(
        ...,
        description="Foreign Key (UUID) of target Provider entity.",
    )
    service_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of the specific capability or service being invoked.",
    )
    payload: dict[str, Any] = Field(
        default_factory=dict,
        description="Execution request parameters and input payload.",
    )

    @field_validator("service_name")
    @classmethod
    def validate_service_name_not_empty(cls, value: str) -> str:
        """Ensure service name contains non-whitespace characters."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("Service name must not be blank or empty whitespace.")
        return stripped


class ExecuteResponse(BaseSchema):
    """Response payload schema containing execution results and settlement metadata."""

    request_id: str = Field(
        ...,
        description="Unique request correlation ID for end-to-end telemetry.",
    )
    provider: str = Field(
        ...,
        description="Human-readable name or ID of executing provider.",
    )
    status: str = Field(
        ...,
        description="Execution status (e.g. 'SUCCESS', 'FAILED', 'TIMEOUT').",
    )
    execution_time_ms: int = Field(
        default=0,
        ge=0,
        description="Measured end-to-end invocation latency in milliseconds.",
    )
    response: dict[str, Any] = Field(
        default_factory=dict,
        description="Output payload returned by provider execution.",
    )

    # Optional Web3 / Blockchain Settlement Metadata
    transaction_hash: Optional[str] = Field(
        default=None,
        description="On-chain settlement transaction hash identifier.",
    )
    payment_status: Optional[str] = Field(
        default=None,
        description="On-chain or off-chain payment status (e.g. 'PAID', 'PENDING').",
    )
    wallet_address: Optional[str] = Field(
        default=None,
        description="Payer or escrow public wallet address.",
    )


__all__ = [
    "ExecuteRequest",
    "ExecuteResponse",
]
from typing import Any

from pydantic import Field

from schemas.common import BaseSchema


class ExecuteRequest(BaseSchema):
    provider_type: str = Field(
        ...,
        description="Selected provider ID."
    )

    user_request: str = Field(
        ...,
        min_length=3,
        description="Original user request."
    )

    payload: dict[str, Any] | None = Field(
        default=None,
        description="Optional structured payload."
    )


class ExecuteResponse(BaseSchema):
    success: bool = True
    message: str
    provider_id: str
    result: Any
    timestamp: str
