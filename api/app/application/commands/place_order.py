from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid4
from datetime import datetime, timedelta

from app.domain.models import Order, OrderType, OrderSide, OrderStatus
from app.domain.services import OrderValidator
from app.domain.events import OrderPlaced


@dataclass
class PlaceOrderCommand:
    user_id: UUID
    portfolio_id: UUID
    ticker: str
    side: str  # "buy" | "sell"
    order_type: str  # "market" | "limit" | "stop_loss"
    quantity: int
    limit_price: Decimal | None = None
    stop_price: Decimal | None = None
    idempotency_key: str = ""
    exchange: str = "US"


class PlaceOrderHandler:
    def __init__(self, order_repo, portfolio_repo, price_feed, event_store):
        self.order_repo = order_repo
        self.portfolio_repo = portfolio_repo
        self.price_feed = price_feed
        self.event_store = event_store
        self.validator = OrderValidator()

    async def handle(self, cmd: PlaceOrderCommand) -> dict:
        # Idempotency check
        if cmd.idempotency_key:
            existing = await self.order_repo.get_by_idempotency_key(cmd.idempotency_key)
            if existing:
                return {"order_id": str(existing.id), "status": existing.status.value, "idempotent": True}

        # Get current price for validation
        quote = await self.price_feed.get_quote(cmd.ticker)
        if not quote:
            return {"error": f"Could not get price for {cmd.ticker}"}

        current_price = quote.price
        portfolio = await self.portfolio_repo.get_by_id(cmd.portfolio_id)
        if not portfolio:
            return {"error": "Portfolio not found"}

        side = OrderSide(cmd.side)

        # Validate
        if side == OrderSide.BUY:
            price_to_check = cmd.limit_price or current_price
            errors = self.validator.validate_buy(portfolio.cash_balance, price_to_check, cmd.quantity)
        else:
            held = 0
            for p in portfolio.positions:
                if p.ticker == cmd.ticker:
                    held = p.quantity
                    break
            errors = self.validator.validate_sell(held, cmd.quantity)

        if cmd.limit_price is not None:
            errors.extend(self.validator.validate_limit_price(cmd.limit_price, cmd.side))

        if errors:
            return {"error": "; ".join(e.message for e in errors)}

        # Create order
        order = Order(
            id=uuid4(),
            user_id=cmd.user_id,
            portfolio_id=cmd.portfolio_id,
            ticker=cmd.ticker,
            exchange=cmd.exchange,
            order_type=OrderType(cmd.order_type),
            side=side,
            quantity=cmd.quantity,
            limit_price=cmd.limit_price,
            stop_price=cmd.stop_price,
            idempotency_key=cmd.idempotency_key,
            expires_at=datetime.utcnow() + timedelta(days=1) if cmd.order_type != "market" else None,
        )

        saved = await self.order_repo.create(order)

        # Emit event
        event = OrderPlaced(
            order_id=saved.id, user_id=cmd.user_id, ticker=cmd.ticker,
            side=cmd.side, order_type=cmd.order_type, quantity=cmd.quantity,
            limit_price=cmd.limit_price,
        )
        await self.event_store.append(saved.id, event)

        return {
            "order_id": str(saved.id),
            "status": saved.status.value,
            "ticker": saved.ticker,
            "side": saved.side.value,
            "order_type": saved.order_type.value,
            "quantity": saved.quantity,
            "current_price": str(current_price),
        }
