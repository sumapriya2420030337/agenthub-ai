from fastapi import FastAPI

from config import settings

app = FastAPI(

    title=settings.APP_NAME,

    version=settings.APP_VERSION,

)


@app.get("/")

def root():

    return {

        "project": settings.APP_NAME,

        "version": settings.APP_VERSION,

        "status": "running"

from api.broker import router as broker_router
from api.execute import router as execute_router
from config import settings
from middleware.request_timer import RequestTimerMiddleware

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

app.add_middleware(RequestTimerMiddleware)

app.include_router(broker_router)
app.include_router(execute_router)


@app.get("/health")
async def health():
    return {
        "success": True,
        "message": "Backend AI is running",
        "data": {
            "status": "healthy",
        },
    }