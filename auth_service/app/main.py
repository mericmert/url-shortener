from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import router as api_router
from app.core.db import engine, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    engine.dispose()


app = FastAPI(
    title="Authentication Service",
    description="A Restful API for user authentication",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/utils/docs",
    redoc_url="/utils/redoc",
    openapi_url="/utils/openapi.json",
)

app.include_router(api_router)
