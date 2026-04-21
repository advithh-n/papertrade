import json
from app.infrastructure.cache.redis_client import redis_pool


class RedisEventBus:
    CHANNEL = "papertrade:events"

    async def publish(self, event_type: str, data: dict) -> None:
        message = json.dumps({"type": event_type, "data": data}, default=str)
        await redis_pool.publish(self.CHANNEL, message)

    async def subscribe(self):
        pubsub = redis_pool.pubsub()
        await pubsub.subscribe(self.CHANNEL)
        return pubsub
