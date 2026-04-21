from app.infrastructure.cache.redis_client import redis_pool


async def check_idempotency(key: str) -> str | None:
    if not key:
        return None
    cached = await redis_pool.get(f"idempotency:{key}")
    return cached


async def set_idempotency(key: str, result: str, ttl: int = 86400) -> None:
    if key:
        await redis_pool.set(f"idempotency:{key}", result, ex=ttl)
