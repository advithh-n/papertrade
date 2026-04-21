from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from decimal import Decimal
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.repositories.order_repo import SQLAlchemyOrderRepository
from app.infrastructure.persistence.repositories.portfolio_repo import SQLAlchemyPortfolioRepository
from app.infrastructure.market_data.yfinance_adapter import YFinanceAdapter
from app.infrastructure.events.event_store import PostgresEventStore
from app.infrastructure.events.event_bus import RedisEventBus
from app.infrastructure.auth.dependencies import get_current_user
from app.application.commands.place_order import PlaceOrderCommand, PlaceOrderHandler
from app.application.commands.cancel_order import CancelOrderCommand, CancelOrderHandler
from app.application.commands.execute_trade import ExecuteTradeCommand, ExecuteTradeHandler
from app.domain.models import User

router = APIRouter()


class PlaceOrderRequest(BaseModel):
    ticker: str
    side: str
    order_type: str = "market"
    quantity: int
    limit_price: Decimal | None = None
    stop_price: Decimal | None = None
    idempotency_key: str = ""
    exchange: str = "US"


@router.post("/order")
async def place_order(req: PlaceOrderRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    order_repo = SQLAlchemyOrderRepository(db)
    portfolio_repo = SQLAlchemyPortfolioRepository(db)
    price_feed = YFinanceAdapter()
    event_store = PostgresEventStore(db)

    portfolio = await portfolio_repo.get_by_user_id(user.id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    handler = PlaceOrderHandler(order_repo, portfolio_repo, price_feed, event_store)
    cmd = PlaceOrderCommand(
        user_id=user.id, portfolio_id=portfolio.id,
        ticker=req.ticker.upper(), side=req.side, order_type=req.order_type,
        quantity=req.quantity, limit_price=req.limit_price,
        stop_price=req.stop_price, idempotency_key=req.idempotency_key,
        exchange=req.exchange,
    )
    result = await handler.handle(cmd)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    # Auto-execute market orders
    if req.order_type == "market":
        trade_repo = _get_trade_repo(db)
        event_bus = RedisEventBus()
        exec_handler = ExecuteTradeHandler(order_repo, portfolio_repo, trade_repo, event_store, event_bus)
        quote = await price_feed.get_quote(req.ticker.upper())
        if quote:
            exec_result = await exec_handler.handle(ExecuteTradeCommand(
                order_id=UUID(result["order_id"]),
                execution_price=quote.price,
            ))
            if "error" not in exec_result:
                result.update(exec_result)

    return result


def _get_trade_repo(db):
    from app.infrastructure.persistence.models import TradeModel
    from sqlalchemy import select, func

    class SimpleTradeRepo:
        def __init__(self, session):
            self.session = session

        async def create(self, trade: dict) -> dict:
            from uuid import UUID as _UUID
            m = TradeModel(
                id=_UUID(trade["id"]), order_id=_UUID(trade["order_id"]),
                user_id=_UUID(trade["user_id"]), portfolio_id=_UUID(trade["portfolio_id"]),
                ticker=trade["ticker"], exchange=trade.get("exchange", "US"),
                side=trade["side"], quantity=trade["quantity"],
                price=Decimal(trade["price"]), total_value=Decimal(trade["total_value"]),
                fee=Decimal(trade.get("fee", "0")),
            )
            self.session.add(m)
            await self.session.commit()
            return trade

        async def get_by_user(self, user_id, limit=50, offset=0):
            result = await self.session.execute(
                select(TradeModel).where(TradeModel.user_id == user_id)
                .order_by(TradeModel.executed_at.desc()).limit(limit).offset(offset)
            )
            return [
                {"id": str(t.id), "order_id": str(t.order_id), "ticker": t.ticker,
                 "side": t.side, "quantity": t.quantity, "price": str(t.price),
                 "total_value": str(t.total_value), "executed_at": t.executed_at.isoformat()}
                for t in result.scalars().all()
            ]

        async def count_by_user(self, user_id):
            result = await self.session.execute(
                select(func.count()).select_from(TradeModel).where(TradeModel.user_id == user_id)
            )
            return result.scalar() or 0

    return SimpleTradeRepo(db)


@router.delete("/order/{order_id}")
async def cancel_order(order_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    order_repo = SQLAlchemyOrderRepository(db)
    event_store = PostgresEventStore(db)
    handler = CancelOrderHandler(order_repo, event_store)
    result = await handler.handle(CancelOrderCommand(order_id=order_id, user_id=user.id))
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/history")
async def trade_history(
    limit: int = 50, offset: int = 0,
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    from app.application.queries.get_trade_history import GetTradeHistoryQuery, GetTradeHistoryHandler
    handler = GetTradeHistoryHandler(_get_trade_repo(db))
    return await handler.handle(GetTradeHistoryQuery(user_id=user.id, limit=limit, offset=offset))


@router.get("/active")
async def active_orders(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyOrderRepository(db)
    orders = await repo.get_active_orders(user.id)
    return {"orders": [
        {"id": str(o.id), "ticker": o.ticker, "side": o.side.value,
         "order_type": o.order_type.value, "quantity": o.quantity,
         "limit_price": str(o.limit_price) if o.limit_price else None,
         "stop_price": str(o.stop_price) if o.stop_price else None,
         "status": o.status.value, "created_at": o.created_at.isoformat()}
        for o in orders
    ]}
