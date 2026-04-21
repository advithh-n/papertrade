from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4


@dataclass
class Position:
    ticker: str = ""
    exchange: str = ""
    quantity: int = 0
    avg_cost: Decimal = Decimal("0")
    current_price: Decimal = Decimal("0")

    @property
    def market_value(self) -> Decimal:
        return self.current_price * self.quantity

    @property
    def cost_basis(self) -> Decimal:
        return self.avg_cost * self.quantity

    @property
    def unrealized_pnl(self) -> Decimal:
        return self.market_value - self.cost_basis

    @property
    def unrealized_pnl_pct(self) -> Decimal:
        if self.cost_basis == 0:
            return Decimal("0")
        return (self.unrealized_pnl / self.cost_basis) * 100


@dataclass
class Portfolio:
    id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    name: str = "My Portfolio"
    cash_balance: Decimal = Decimal("100000.00")
    initial_balance: Decimal = Decimal("100000.00")
    realized_pnl: Decimal = Decimal("0")
    created_at: datetime = field(default_factory=datetime.utcnow)
    positions: list[Position] = field(default_factory=list)

    @property
    def total_market_value(self) -> Decimal:
        return sum((p.market_value for p in self.positions), Decimal("0"))

    @property
    def total_value(self) -> Decimal:
        return self.cash_balance + self.total_market_value

    @property
    def total_return(self) -> Decimal:
        return self.total_value - self.initial_balance

    @property
    def total_return_pct(self) -> Decimal:
        if self.initial_balance == 0:
            return Decimal("0")
        return (self.total_return / self.initial_balance) * 100

    def can_afford(self, amount: Decimal) -> bool:
        return self.cash_balance >= amount

    def debit(self, amount: Decimal) -> None:
        if not self.can_afford(amount):
            raise ValueError(f"Insufficient funds: have {self.cash_balance}, need {amount}")
        self.cash_balance -= amount

    def credit(self, amount: Decimal) -> None:
        self.cash_balance += amount
