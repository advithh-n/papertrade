from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4


class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP_LOSS = "stop_loss"


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


class OrderStatus(str, Enum):
    PENDING = "pending"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    REJECTED = "rejected"


@dataclass
class Order:
    id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    portfolio_id: UUID = field(default_factory=uuid4)
    ticker: str = ""
    exchange: str = ""
    order_type: OrderType = OrderType.MARKET
    side: OrderSide = OrderSide.BUY
    quantity: int = 0
    limit_price: Decimal | None = None
    stop_price: Decimal | None = None
    filled_quantity: int = 0
    filled_avg_price: Decimal | None = None
    status: OrderStatus = OrderStatus.PENDING
    idempotency_key: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: datetime | None = None

    @property
    def is_active(self) -> bool:
        return self.status in (OrderStatus.PENDING, OrderStatus.PARTIALLY_FILLED)

    @property
    def remaining_quantity(self) -> int:
        return self.quantity - self.filled_quantity

    def can_fill_at(self, current_price: Decimal) -> bool:
        if self.order_type == OrderType.MARKET:
            return True
        if self.order_type == OrderType.LIMIT:
            if self.side == OrderSide.BUY:
                return current_price <= (self.limit_price or Decimal("0"))
            return current_price >= (self.limit_price or Decimal("inf"))
        if self.order_type == OrderType.STOP_LOSS:
            if self.side == OrderSide.SELL:
                return current_price <= (self.stop_price or Decimal("0"))
            return current_price >= (self.stop_price or Decimal("inf"))
        return False

    def fill(self, price: Decimal, quantity: int | None = None) -> None:
        qty = quantity or self.remaining_quantity
        if qty <= 0 or qty > self.remaining_quantity:
            raise ValueError(f"Invalid fill quantity: {qty}")
        if self.filled_avg_price is None:
            self.filled_avg_price = price
        else:
            total_cost = self.filled_avg_price * self.filled_quantity + price * qty
            self.filled_avg_price = total_cost / (self.filled_quantity + qty)
        self.filled_quantity += qty
        self.status = OrderStatus.FILLED if self.filled_quantity >= self.quantity else OrderStatus.PARTIALLY_FILLED
        self.updated_at = datetime.utcnow()

    def cancel(self) -> None:
        if not self.is_active:
            raise ValueError(f"Cannot cancel order in status {self.status}")
        self.status = OrderStatus.CANCELLED
        self.updated_at = datetime.utcnow()
