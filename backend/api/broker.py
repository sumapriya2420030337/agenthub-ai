from fastapi import APIRouter, HTTPException

from broker.broker import Broker
from schemas.broker import BrokerRequest
from utils.helpers import success_response

router = APIRouter(
    prefix="/broker",
    tags=["Broker"],
)

broker = Broker()


@router.post("")
async def recommend(request: BrokerRequest):
    try:
        result = await broker.recommend(request.user_request)

        return success_response(
            data=result,
            message="Provider recommendation generated successfully",
        )

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=str(e),
        )