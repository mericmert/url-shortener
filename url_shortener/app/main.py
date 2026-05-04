from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.api import router as api_router
from app.core.db import init_db, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    engine.dispose()


app = FastAPI(
    title="URL Shortener Service",
    description="A Restful API for shortening URLs",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/utils/docs",
    redoc_url="/utils/redoc",
    openapi_url="/utils/openapi.json",
)

app.include_router(api_router)
