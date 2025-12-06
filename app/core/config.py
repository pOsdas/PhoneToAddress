from dotenv import load_dotenv
from pydantic import BaseModel, PostgresDsn
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
env_path = BASE_DIR / ".env"

load_dotenv(env_path, encoding='utf-8', override=True)


class RunModel(BaseModel):
    host: str = "127.0.0.1"
    port: int = 8000


class ApiV1Prefix(BaseModel):
    prefix: str = "/v1"


class ApiPrefix(BaseModel):
    prefix: str = "/api"
    v1: ApiV1Prefix = ApiV1Prefix()


class DataBaseConfig(BaseModel):
    url: str
    echo: bool = False
    echo_pool: bool = False
    pool_pre_ping: bool = True
    max_overflow: int = 10
    pool_size: int = 50
    pool_recycle: int = 600

    naming_conventions: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "pk": "pk_%(table_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    }


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        env_prefix="PTA_SERVICE__",
        env_nested_delimiter="__"
    )
    # Base
    project_name: str
    version: str
    secret_key: str
    debug: bool = False

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Security
    session_https_only: bool = False
    session_same_site: str = "lax"
    cors_allow_origins: str

    run: RunModel = RunModel()
    api: ApiPrefix = ApiPrefix()
    db: DataBaseConfig


settings = Settings()
