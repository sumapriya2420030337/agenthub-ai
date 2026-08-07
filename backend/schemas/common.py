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