from fastapi import APIRouter

from app.api.routers.urls import router as urls_router
from app.api.routers.utils import router as utils_router

router = APIRouter()

router.include_router(urls_router)
router.include_router(utils_router)
