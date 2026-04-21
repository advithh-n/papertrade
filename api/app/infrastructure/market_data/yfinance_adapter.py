import json
import yfinance as yf
from decimal import Decimal
from app.domain.ports.price_feed import StockQuote, StockHistory
from app.infrastructure.cache.redis_client import cache_get, cache_set
import structlog

log = structlog.get_logger()


class YFinanceAdapter:
    CACHE_TTL = 60  # 1 minute for quotes
    HISTORY_CACHE_TTL = 300  # 5 minutes for history

    async def get_quote(self, ticker: str) -> StockQuote | None:
        cache_key = f"quote:{ticker}"
        cached = await cache_get(cache_key)
        if cached:
            data = json.loads(cached)
            return StockQuote(**{k: Decimal(str(v)) if isinstance(v, (int, float)) and k != "volume" else v for k, v in data.items()})

        try:
            t = yf.Ticker(ticker)
            info = t.info
            if not info or "regularMarketPrice" not in info:
                return None
            price = info.get("regularMarketPrice", 0)
            quote = StockQuote(
                ticker=ticker,
                exchange=info.get("exchange", ""),
                price=Decimal(str(price)),
                open=Decimal(str(info.get("regularMarketOpen", price))),
                high=Decimal(str(info.get("regularMarketDayHigh", price))),
                low=Decimal(str(info.get("regularMarketDayLow", price))),
                previous_close=Decimal(str(info.get("regularMarketPreviousClose", price))),
                volume=info.get("regularMarketVolume", 0) or 0,
                change=Decimal(str(info.get("regularMarketChange", 0))),
                change_pct=Decimal(str(info.get("regularMarketChangePercent", 0))),
                name=info.get("shortName", ticker),
                currency=info.get("currency", "USD"),
                market_cap=Decimal(str(info.get("marketCap", 0))) if info.get("marketCap") else None,
            )
            await cache_set(cache_key, json.dumps({
                "ticker": quote.ticker, "exchange": quote.exchange,
                "price": str(quote.price), "open": str(quote.open),
                "high": str(quote.high), "low": str(quote.low),
                "previous_close": str(quote.previous_close),
                "volume": quote.volume, "change": str(quote.change),
                "change_pct": str(quote.change_pct), "name": quote.name,
                "currency": quote.currency,
                "market_cap": str(quote.market_cap) if quote.market_cap else None,
            }), self.CACHE_TTL)
            return quote
        except Exception as e:
            log.error("yfinance_quote_error", ticker=ticker, error=str(e))
            return None

    async def get_history(self, ticker: str, period: str = "1mo", interval: str = "1d") -> StockHistory | None:
        cache_key = f"history:{ticker}:{period}:{interval}"
        cached = await cache_get(cache_key)
        if cached:
            data = json.loads(cached)
            return StockHistory(**data)
        try:
            t = yf.Ticker(ticker)
            df = t.history(period=period, interval=interval)
            if df.empty:
                return None
            history = StockHistory(
                ticker=ticker,
                dates=[d.strftime("%Y-%m-%d") for d in df.index],
                opens=df["Open"].tolist(),
                highs=df["High"].tolist(),
                lows=df["Low"].tolist(),
                closes=df["Close"].tolist(),
                volumes=df["Volume"].astype(int).tolist(),
            )
            await cache_set(cache_key, json.dumps({
                "ticker": history.ticker, "dates": history.dates,
                "opens": history.opens, "highs": history.highs,
                "lows": history.lows, "closes": history.closes,
                "volumes": history.volumes,
            }), self.HISTORY_CACHE_TTL)
            return history
        except Exception as e:
            log.error("yfinance_history_error", ticker=ticker, error=str(e))
            return None

    async def search(self, query: str) -> list[dict]:
        cache_key = f"search:{query}"
        cached = await cache_get(cache_key)
        if cached:
            return json.loads(cached)
        try:
            results = []
            for suffix, exchange in [("", "US"), (".AX", "ASX")]:
                ticker = query.upper() + suffix
                t = yf.Ticker(ticker)
                info = t.info
                if info and info.get("regularMarketPrice"):
                    results.append({
                        "ticker": ticker, "name": info.get("shortName", ticker),
                        "exchange": exchange, "type": info.get("quoteType", "EQUITY"),
                    })
            await cache_set(cache_key, json.dumps(results), 600)
            return results
        except Exception as e:
            log.error("yfinance_search_error", query=query, error=str(e))
            return []
