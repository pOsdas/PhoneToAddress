import os
import redis.asyncio as Redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

redis_client = Redis.from_url(REDIS_URL, decode_responses=True)


async def ping_redis() -> bool:
    try:
        return await redis_client.ping()
    except Exception:
        return False
