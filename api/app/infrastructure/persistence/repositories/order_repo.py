from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.models import OrderModel
from app.domain.models import Order, OrderType, OrderSide, OrderStatus


class SQLAlchemyOrderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, m: OrderModel) -> Order:
        return Order(
            id=m.id, user_id=m.user_id, portfolio_id=m.portfolio_id,
            ticker=m.ticker, exchange=m.exchange,
            order_type=OrderType(m.order_type), side=OrderSide(m.side),
            quantity=m.quantity, limit_price=m.limit_price, stop_price=m.stop_price,
            filled_quantity=m.filled_quantity, filled_avg_price=m.filled_avg_price,
            status=OrderStatus(m.status), idempotency_key=m.idempotency_key or "",
            created_at=m.created_at, updated_at=m.updated_at, expires_at=m.expires_at,
        )

    async def get_by_id(self, order_id: UUID) -> Order | None:
        result = await self.session.execute(select(OrderModel).where(OrderModel.id == order_id))
        m = result.scalar_one_or_none()
        return self._to_domain(m) if m else None

    async def get_active_orders(self, user_id: UUID) -> list[Order]:
        result = await self.session.execute(
            select(OrderModel).where(
                OrderModel.user_id == user_id,
                OrderModel.status.in_(["pending", "partially_filled"]),
            )
        )
        return [self._to_domain(m) for m in result.scalars().all()]

    async def get_by_idempotency_key(self, key: str) -> Order | None:
        result = await self.session.execute(
            select(OrderModel).where(OrderModel.idempotency_key == key)
        )
        m = result.scalar_one_or_none()
        return self._to_domain(m) if m else None

    async def create(self, order: Order) -> Order:
        m = OrderModel(
            id=order.id, user_id=order.user_id, portfolio_id=order.portfolio_id,
            ticker=order.ticker, exchange=order.exchange,
            order_type=order.order_type.value, side=order.side.value,
            quantity=order.quantity, limit_price=order.limit_price,
            stop_price=order.stop_price, filled_quantity=order.filled_quantity,
            filled_avg_price=order.filled_avg_price, status=order.status.value,
            idempotency_key=order.idempotency_key or None,
            created_at=order.created_at, updated_at=order.updated_at,
            expires_at=order.expires_at,
        )
        self.session.add(m)
        await self.session.commit()
        await self.session.refresh(m)
        return self._to_domain(m)

    async def update(self, order: Order) -> Order:
        result = await self.session.execute(select(OrderModel).where(OrderModel.id == order.id))
        m = result.scalar_one()
        m.filled_quantity = order.filled_quantity
        m.filled_avg_price = order.filled_avg_price
        m.status = order.status.value
        m.updated_at = order.updated_at
        await self.session.commit()
        return self._to_domain(m)

    async def get_pending_limit_orders(self) -> list[Order]:
        result = await self.session.execute(
            select(OrderModel).where(
                OrderModel.status == "pending",
                OrderModel.order_type.in_(["limit", "stop_loss"]),
            )
        )
        return [self._to_domain(m) for m in result.scalars().all()]
