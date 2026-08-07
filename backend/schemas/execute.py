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