from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.infrastructure.events.event_bus import RedisEventBus
import json

router = APIRouter()

connections: list[WebSocket] = []


@router.websocket("/live")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connections.append(websocket)
    bus = RedisEventBus()
    pubsub = await bus.subscribe()
    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                data = message["data"]
                await websocket.send_text(data if isinstance(data, str) else data.decode())
    except WebSocketDisconnect:
        pass
    finally:
        connections.remove(websocket)
        await pubsub.unsubscribe()
