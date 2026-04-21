import asyncio
import json
import structlog
from app.infrastructure.market_data.yfinance_adapter import YFinanceAdapter
from app.infrastructure.cache.redis_client import redis_pool
from app.infrastructure.events.event_bus import RedisEventBus

log = structlog.get_logger()


async def price_update_loop():
    price_feed = YFinanceAdapter()
    event_bus = RedisEventBus()
    tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "BHP.AX", "CBA.AX", "CSL.AX"]

    while True:
        try:
            for ticker in tickers:
                quote = await price_feed.get_quote(ticker)
                if quote:
                    await event_bus.publish("PriceUpdate", {
                        "ticker": quote.ticker, "price": str(quote.price),
                        "change": str(quote.change), "change_pct": str(quote.change_pct),
                    })
            log.info("price_update_complete", count=len(tickers))
        except Exception as e:
            log.error("price_update_error", error=str(e))
        await asyncio.sleep(60)
