import redis.asyncio as redis
from app.config import settings

redis_pool = redis.from_url(settings.redis_url, decode_responses=True)


async def get_redis() -> redis.Redis:
    return redis_pool


async def cache_get(key: str) -> str | None:
    return await redis_pool.get(key)


async def cache_set(key: str, value: str, ttl: int = 300) -> None:
    await redis_pool.set(key, value, ex=ttl)


async def cache_delete(key: str) -> None:
    await redis_pool.delete(key)
