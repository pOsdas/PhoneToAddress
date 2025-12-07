import uvicorn
from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import router as app_router
from app.core.redis_client import ping_redis

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    https_only=False,
    same_site="lax",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router=app_router)


@app.get("/", tags=["root"])
async def root():
    return {
        "service": settings.project_name,
        "version": settings.version,
        "status": "ok",
    }


@app.get("/health/", tags=["health"])
async def health():
    """
    Health check endpoint
    """
    try:
        redis_ok = await ping_redis()
    except Exception:
        redis_ok = False

    if redis_ok is False:
        return {"redis": redis_ok, "status": "degraded"}, 503

    return {"redis": redis_ok, "status": "ok"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.run.host,
        port=settings.run.port,
        reload=True
    )