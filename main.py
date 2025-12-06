import uvicorn
import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.models import Base
from app.api import router as app_router
from app.core.models.db_helper import db_helper
from app.core.redis_client import redis_client, ping_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor() as executor:
        await loop.run_in_executor(executor, db_helper.create_db_if_not_exists)

    async with db_helper.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield
    # shutdown
    await db_helper.dispose()


app = FastAPI(
    lifespan=lifespan
)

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


@app.get("/health", tags=["health"])
async def health():
    """
    Health check endpoint
    """
    try:
        redis_ok = await redis_client.ping()
    except Exception:
        redis_ok = False

    try:
        db_ok = await db_helper.ping()
    except Exception:
        db_ok = False

    if redis_ok is False or db_ok is False:
        return {"redis": redis_ok, "db": db_ok, "status": "degraded"}, 503

    return {"redis": redis_ok, "db": db_ok, "status": "ok"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.run.host,
        port=settings.run.port,
        reload=True
    )