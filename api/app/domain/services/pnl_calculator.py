from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from collections import deque


@dataclass
class LotEntry:
    quantity: int
    cost_per_share: Decimal


class PnLCalculator:
    """FIFO cost basis P&L calculator."""

    def __init__(self):
        self._lots: dict[str, deque[LotEntry]] = {}

    def add_lot(self, ticker: str, quantity: int, price: Decimal) -> None:
        if ticker not in self._lots:
            self._lots[ticker] = deque()
        self._lots[ticker].append(LotEntry(quantity=quantity, cost_per_share=price))

    def realize_pnl(self, ticker: str, quantity: int, sell_price: Decimal) -> Decimal:
        if ticker not in self._lots:
            raise ValueError(f"No lots for {ticker}")
        lots = self._lots[ticker]
        remaining = quantity
        total_pnl = Decimal("0")
        while remaining > 0 and lots:
            lot = lots[0]
            take = min(remaining, lot.quantity)
            total_pnl += (sell_price - lot.cost_per_share) * take
            lot.quantity -= take
            remaining -= take
            if lot.quantity == 0:
                lots.popleft()
        if remaining > 0:
            raise ValueError(f"Not enough lots for {ticker}: {remaining} shares unmatched")
        return total_pnl

    def avg_cost(self, ticker: str) -> Decimal:
        if ticker not in self._lots or not self._lots[ticker]:
            return Decimal("0")
        lots = self._lots[ticker]
        total_cost = sum(l.cost_per_share * l.quantity for l in lots)
        total_qty = sum(l.quantity for l in lots)
        if total_qty == 0:
            return Decimal("0")
        return total_cost / total_qty

    def total_quantity(self, ticker: str) -> int:
        if ticker not in self._lots:
            return 0
        return sum(l.quantity for l in self._lots[ticker])

    def unrealized_pnl(self, ticker: str, current_price: Decimal) -> Decimal:
        if ticker not in self._lots:
            return Decimal("0")
        total = Decimal("0")
        for lot in self._lots[ticker]:
            total += (current_price - lot.cost_per_share) * lot.quantity
        return total
