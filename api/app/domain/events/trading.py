from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4


@dataclass(frozen=True)
class DomainEvent:
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)


@dataclass(frozen=True)
class OrderPlaced(DomainEvent):
    order_id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    ticker: str = ""
    side: str = ""
    order_type: str = ""
    quantity: int = 0
    limit_price: Decimal | None = None


@dataclass(frozen=True)
class OrderCancelled(DomainEvent):
    order_id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    reason: str = ""


@dataclass(frozen=True)
class TradeExecuted(DomainEvent):
    trade_id: UUID = field(default_factory=uuid4)
    order_id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    ticker: str = ""
    side: str = ""
    quantity: int = 0
    price: Decimal = Decimal("0")
    total_value: Decimal = Decimal("0")


@dataclass(frozen=True)
class PositionUpdated(DomainEvent):
    user_id: UUID = field(default_factory=uuid4)
    portfolio_id: UUID = field(default_factory=uuid4)
    ticker: str = ""
    new_quantity: int = 0
    avg_cost: Decimal = Decimal("0")
