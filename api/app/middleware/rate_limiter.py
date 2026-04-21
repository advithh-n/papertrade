import time
from fastapi import HTTPException, Request
from app.infrastructure.cache.redis_client import redis_pool


async def check_rate_limit(request: Request, limit: int = 60, window: int = 60):
    client_ip = request.client.host if request.client else "unknown"
    path = request.url.path
    key = f"rate:{client_ip}:{path}"
    current = await redis_pool.get(key)
    if current and int(current) >= limit:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    pipe = redis_pool.pipeline()
    pipe.incr(key)
    pipe.expire(key, window)
    await pipe.execute()
