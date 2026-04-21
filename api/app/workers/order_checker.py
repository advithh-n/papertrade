import asyncio
import structlog
from app.infrastructure.persistence.database import async_session
from app.infrastructure.persistence.repositories.order_repo import SQLAlchemyOrderRepository
from app.infrastructure.persistence.repositories.portfolio_repo import SQLAlchemyPortfolioRepository
from app.infrastructure.market_data.yfinance_adapter import YFinanceAdapter
from app.infrastructure.events.event_store import PostgresEventStore
from app.infrastructure.events.event_bus import RedisEventBus
from app.application.commands.execute_trade import ExecuteTradeCommand, ExecuteTradeHandler

log = structlog.get_logger()


async def order_check_loop():
    price_feed = YFinanceAdapter()
    while True:
        try:
            async with async_session() as db:
                order_repo = SQLAlchemyOrderRepository(db)
                portfolio_repo = SQLAlchemyPortfolioRepository(db)
                event_store = PostgresEventStore(db)
                event_bus = RedisEventBus()

                from app.routes.trades import _get_trade_repo
                trade_repo = _get_trade_repo(db)

                handler = ExecuteTradeHandler(order_repo, portfolio_repo, trade_repo, event_store, event_bus)
                pending = await order_repo.get_pending_limit_orders()

                for order in pending:
                    quote = await price_feed.get_quote(order.ticker)
                    if not quote:
                        continue
                    if order.can_fill_at(quote.price):
                        result = await handler.handle(ExecuteTradeCommand(
                            order_id=order.id, execution_price=quote.price,
                        ))
                        if "error" not in result:
                            log.info("limit_order_filled", order_id=str(order.id), ticker=order.ticker, price=str(quote.price))
        except Exception as e:
            log.error("order_check_error", error=str(e))
        await asyncio.sleep(30)
