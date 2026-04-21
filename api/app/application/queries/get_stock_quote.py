from __future__ import annotations
from dataclasses import dataclass


@dataclass
class GetStockQuoteQuery:
    ticker: str


class GetStockQuoteHandler:
    def __init__(self, price_feed):
        self.price_feed = price_feed

    async def handle(self, query: GetStockQuoteQuery) -> dict | None:
        quote = await self.price_feed.get_quote(query.ticker)
        if not quote:
            return None
        return {
            "ticker": quote.ticker,
            "exchange": quote.exchange,
            "price": str(quote.price),
            "open": str(quote.open),
            "high": str(quote.high),
            "low": str(quote.low),
            "previous_close": str(quote.previous_close),
            "volume": quote.volume,
            "change": str(quote.change),
            "change_pct": str(quote.change_pct),
            "name": quote.name,
            "currency": quote.currency,
            "market_cap": str(quote.market_cap) if quote.market_cap else None,
        }
