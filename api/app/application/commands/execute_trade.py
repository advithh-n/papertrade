from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid4
from datetime import datetime

from app.domain.models import Order, OrderSide, Trade, Position
from app.domain.events import TradeExecuted, PositionUpdated
from app.domain.services import XPEngine


@dataclass
class ExecuteTradeCommand:
    order_id: UUID
    execution_price: Decimal


class ExecuteTradeHandler:
    def __init__(self, order_repo, portfolio_repo, trade_repo, event_store, event_bus):
        self.order_repo = order_repo
        self.portfolio_repo = portfolio_repo
        self.trade_repo = trade_repo
        self.event_store = event_store
        self.event_bus = event_bus
        self.xp_engine = XPEngine()

    async def handle(self, cmd: ExecuteTradeCommand) -> dict:
        order = await self.order_repo.get_by_id(cmd.order_id)
        if not order or not order.is_active:
            return {"error": "Order not found or not active"}

        portfolio = await self.portfolio_repo.get_by_id(order.portfolio_id)
        if not portfolio:
            return {"error": "Portfolio not found"}

        price = cmd.execution_price
        quantity = order.remaining_quantity
        total_value = price * quantity

        # Execute based on side
        if order.side == OrderSide.BUY:
            if not portfolio.can_afford(total_value):
                return {"error": "Insufficient funds"}
            portfolio.debit(total_value)

            # Update or create position
            existing = None
            for p in portfolio.positions:
                if p.ticker == order.ticker:
                    existing = p
                    break
            if existing:
                total_cost = existing.avg_cost * existing.quantity + price * quantity
                new_qty = existing.quantity + quantity
                existing.avg_cost = total_cost / new_qty
                existing.quantity = new_qty
            else:
                existing = Position(
                    ticker=order.ticker, exchange=order.exchange,
                    quantity=quantity, avg_cost=price,
                )
                portfolio.positions.append(existing)

            await self.portfolio_repo.upsert_holding(portfolio.id, existing)

        else:  # SELL
            existing = None
            for p in portfolio.positions:
                if p.ticker == order.ticker:
                    existing = p
                    break
            if not existing or existing.quantity < quantity:
                return {"error": "Insufficient holdings"}

            realized = (price - existing.avg_cost) * quantity
            portfolio.credit(total_value)
            portfolio.realized_pnl += realized

            existing.quantity -= quantity
            if existing.quantity == 0:
                await self.portfolio_repo.delete_holding(portfolio.id, order.ticker)
            else:
                await self.portfolio_repo.upsert_holding(portfolio.id, existing)

        # Fill order
        order.fill(price, quantity)
        await self.order_repo.update(order)
        await self.portfolio_repo.update(portfolio)

        # Record trade
        trade_id = uuid4()
        trade_data = {
            "id": str(trade_id), "order_id": str(order.id),
            "user_id": str(order.user_id), "portfolio_id": str(portfolio.id),
            "ticker": order.ticker, "exchange": order.exchange,
            "side": order.side.value, "quantity": quantity,
            "price": str(price), "total_value": str(total_value),
            "fee": "0", "executed_at": datetime.utcnow().isoformat(),
        }
        await self.trade_repo.create(trade_data)

        # Emit events
        event = TradeExecuted(
            trade_id=trade_id, order_id=order.id, user_id=order.user_id,
            ticker=order.ticker, side=order.side.value,
            quantity=quantity, price=price, total_value=total_value,
        )
        await self.event_store.append(order.id, event)
        await self.event_bus.publish("TradeExecuted", trade_data)

        # Calculate XP
        xp = self.xp_engine.trade_xp(total_value)

        return {
            "trade_id": str(trade_id),
            "order_id": str(order.id),
            "ticker": order.ticker,
            "side": order.side.value,
            "quantity": quantity,
            "price": str(price),
            "total_value": str(total_value),
            "xp_earned": xp,
            "new_cash_balance": str(portfolio.cash_balance),
        }
