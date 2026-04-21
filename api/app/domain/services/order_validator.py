from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class ValidationError:
    field: str
    message: str


class OrderValidator:
    MAX_QUANTITY = 100_000
    MIN_QUANTITY = 1
    MAX_ORDER_VALUE = Decimal("1000000")

    def validate_buy(self, cash_balance: Decimal, price: Decimal, quantity: int) -> list[ValidationError]:
        errors: list[ValidationError] = []
        if quantity < self.MIN_QUANTITY:
            errors.append(ValidationError("quantity", f"Minimum quantity is {self.MIN_QUANTITY}"))
        if quantity > self.MAX_QUANTITY:
            errors.append(ValidationError("quantity", f"Maximum quantity is {self.MAX_QUANTITY}"))
        total = price * quantity
        if total > self.MAX_ORDER_VALUE:
            errors.append(ValidationError("value", f"Order value ${total} exceeds maximum ${self.MAX_ORDER_VALUE}"))
        if total > cash_balance:
            errors.append(ValidationError("balance", f"Insufficient funds: need ${total}, have ${cash_balance}"))
        return errors

    def validate_sell(self, held_quantity: int, quantity: int) -> list[ValidationError]:
        errors: list[ValidationError] = []
        if quantity < self.MIN_QUANTITY:
            errors.append(ValidationError("quantity", f"Minimum quantity is {self.MIN_QUANTITY}"))
        if quantity > held_quantity:
            errors.append(ValidationError("quantity", f"Cannot sell {quantity} shares, only hold {held_quantity}"))
        return errors

    def validate_limit_price(self, limit_price: Decimal | None, side: str) -> list[ValidationError]:
        errors: list[ValidationError] = []
        if limit_price is not None and limit_price <= 0:
            errors.append(ValidationError("limit_price", "Limit price must be positive"))
        return errors
