from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4


@dataclass(frozen=True)
class Trade:
    id: UUID = field(default_factory=uuid4)
    order_id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    portfolio_id: UUID = field(default_factory=uuid4)
    ticker: str = ""
    exchange: str = ""
    side: str = ""
    quantity: int = 0
    price: Decimal = Decimal("0")
    total_value: Decimal = Decimal("0")
    fee: Decimal = Decimal("0")
    executed_at: datetime = field(default_factory=datetime.utcnow)
