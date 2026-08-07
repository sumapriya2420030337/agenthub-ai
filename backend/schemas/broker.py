from pydantic import BaseModel, Field

from schemas.common import BaseSchema


class BrokerRequest(BaseSchema):
    user_request: str = Field(
        ...,
        min_length=3,
        description="Natural language request from the user."
    )


class ProviderRecommendation(BaseSchema):
    provider_id: str
    provider_name: str
    score: float
    reason: list[str]


class BrokerResponse(BaseSchema):
    success: bool = True
    message: str
    data: list[ProviderRecommendation]
    timestamp: str