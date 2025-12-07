import os
import redis.asyncio as redis

# DOCKER = os.getenv("PTA_SERVICE__DOCKER", "false").lower() in ("true", "1", "yes")

REDIS_HOST = "redis"  # if DOCKER else "127.0.0.1"
REDIS_PORT = int(os.getenv("PTA_SERVICE__REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("PTA_SERVICE__REDIS_DB", 0))

REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"

redis_client = redis.from_url(REDIS_URL, decode_responses=True)


async def ping_redis() -> bool:
    try:
        return await redis_client.ping()
    except Exception:
        return False
