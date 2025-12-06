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


auth_app = FastAPI(
    lifespan=lifespan
)

auth_app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    https_only=False,
    same_site="lax",
)
auth_app.add_middleware(
    CORSMiddleware,
    secret_key=settings.secret_key,
    allow_origins=["http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

auth_app.include_router(router=app_router)


@auth_app.get("/")
def hello_index():
    return {
        "message": "Hello"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:auth_app",
        host=settings.run.host,
        port=settings.run.port,
        reload=True
    )