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

    }