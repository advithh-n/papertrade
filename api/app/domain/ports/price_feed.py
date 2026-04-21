from __future__ import annotations
from typing import Protocol
from decimal import Decimal
from dataclasses import dataclass


@dataclass
class StockQuote:
    ticker: str
    exchange: str
    price: Decimal
    open: Decimal
    high: Decimal
    low: Decimal
    previous_close: Decimal
    volume: int
    change: Decimal
    change_pct: Decimal
    name: str = ""
    currency: str = "USD"
    market_cap: Decimal | None = None


@dataclass
class StockHistory:
    ticker: str
    dates: list[str]
    opens: list[float]
    highs: list[float]
    lows: list[float]
    closes: list[float]
    volumes: list[int]


class PriceFeed(Protocol):
    async def get_quote(self, ticker: str) -> StockQuote | None: ...
    async def get_history(self, ticker: str, period: str = "1mo", interval: str = "1d") -> StockHistory | None: ...
    async def search(self, query: str) -> list[dict]: ...
