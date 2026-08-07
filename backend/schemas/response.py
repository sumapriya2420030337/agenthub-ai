from typing import Any

from pydantic import Field

from schemas.common import BaseSchema


class APIResponse(BaseSchema):
    success: bool = Field(..., description="Request status")
    message: str = Field(..., description="Response message")
    data: Any = Field(default=None, description="Response payload")
    timestamp: str = Field(..., description="UTC timestamp")