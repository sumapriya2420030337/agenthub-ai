from fastapi import APIRouter, HTTPException

from schemas.execute import ExecuteRequest
from services.execution_service import ExecutionService
from utils.helpers import success_response

router = APIRouter(
    prefix="/execute",
    tags=["Execution"],
)

execution_service = ExecutionService()


@router.post("")
async def execute(request: ExecuteRequest):
    try:
        result = await execution_service.execute(
            provider_type=request.provider_type,
            user_request=request.user_request,
            payload=request.payload,
        )

        return success_response(
            data=result,
            message="Execution completed successfully",
        )

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=str(e),
        )