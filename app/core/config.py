from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)

load_dotenv('.env', encoding='utf-8', override=True)


class RunModel(BaseModel):
    host: str = "127.0.0.1"
    port: int = 8000


class ApiV1Prefix(BaseModel):
    prefix: str = "/v1"


class ApiPrefix(BaseModel):
    prefix: str = "/api"
    v1: ApiV1Prefix = ApiV1Prefix()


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
    docker: bool = True

    # Redis
    redis_host: str
    redis_port: int
    redis_db: int

    # Security
    session_https_only: bool = False
    session_same_site: str = "lax"
    cors_allow_origins: list[str]

    run: RunModel = RunModel()
    api: ApiPrefix = ApiPrefix()


settings = Settings()
