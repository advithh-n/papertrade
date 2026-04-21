import redis.asyncio as redis
from app.infrastructure.cache.redis_client import redis_pool


BOARD_TYPES = ["portfolio_return", "xp", "trades"]
PERIODS = ["daily", "weekly", "monthly", "all_time"]


def _key(board_type: str, period: str) -> str:
    return f"leaderboard:{board_type}:{period}"


async def update_score(board_type: str, period: str, user_id: str, score: float) -> None:
    await redis_pool.zadd(_key(board_type, period), {user_id: score})


async def get_top(board_type: str, period: str, limit: int = 50) -> list[dict]:
    key = _key(board_type, period)
    results = await redis_pool.zrevrange(key, 0, limit - 1, withscores=True)
    return [
        {"user_id": uid, "score": score, "rank": i + 1}
        for i, (uid, score) in enumerate(results)
    ]


async def get_rank(board_type: str, period: str, user_id: str) -> int | None:
    rank = await redis_pool.zrevrank(_key(board_type, period), user_id)
    return rank + 1 if rank is not None else None
