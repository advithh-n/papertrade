from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID
from app.domain.events import OrderCancelled


@dataclass
class CancelOrderCommand:
    order_id: UUID
    user_id: UUID
    reason: str = "User cancelled"


class CancelOrderHandler:
    def __init__(self, order_repo, event_store):
        self.order_repo = order_repo
        self.event_store = event_store

    async def handle(self, cmd: CancelOrderCommand) -> dict:
        order = await self.order_repo.get_by_id(cmd.order_id)
        if not order:
            return {"error": "Order not found"}
        if order.user_id != cmd.user_id:
            return {"error": "Not your order"}
        try:
            order.cancel()
        except ValueError as e:
            return {"error": str(e)}

        await self.order_repo.update(order)
        event = OrderCancelled(order_id=order.id, user_id=cmd.user_id, reason=cmd.reason)
        await self.event_store.append(order.id, event)
        return {"order_id": str(order.id), "status": "cancelled"}
