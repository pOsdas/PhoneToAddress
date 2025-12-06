from fastapi import APIRouter

from app.core.config import settings

from .phones.views import router as phone_router


api_v1_router = APIRouter(
    prefix=settings.api.v1.prefix,
)

api_v1_router.include_router(
    phone_router,
)
