import redis.asyncio as redis
import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

async def get_redis_client():
    return redis.from_url(REDIS_URL, encoding="utf-8", decode_responses=True)