from __future__ import annotations

from decimal import Decimal


class MonetaryAmount:
    """Represents a monetary amount with currency.

    Uses Decimal arithmetic to avoid floating-point precision issues.
    All amounts are stored as Decimal with 6 decimal places precision.

    Rules:
    - Never use binary floating-point (float) for monetary calculations.
    - Always round to 6 decimal places.
    - Mark as estimated when provider billing details are incomplete.
    """

    def __init__(self, value: Decimal, currency: str = "USD") -> None:
        if value < 0:
            raise ValueError("Monetary amount must be non-negative")
        if currency == "":
            raise ValueError("Currency must not be empty")
        self._value = value.quantize(Decimal("0.000001"))
        self._currency = currency

    @property
    def value(self) -> Decimal:
        """Get the monetary value."""
        return self._value

    @property
    def currency(self) -> str:
        """Get the currency code."""
        return self._currency

    def __add__(self, other: "MonetaryAmount") -> "MonetaryAmount":
        if not isinstance(other, MonetaryAmount):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("Cannot add amounts with different currencies")
        return MonetaryAmount(
            self._value + other._value,
            self._currency,
        )

    def __sub__(self, other: "MonetaryAmount") -> "MonetaryAmount":
        if not isinstance(other, MonetaryAmount):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("Cannot subtract amounts with different currencies")
        return MonetaryAmount(
            self._value - other._value,
            self._currency,
        )

    def __mul__(self, multiplier: Decimal) -> "MonetaryAmount":
        if not isinstance(multiplier, Decimal):
            return NotImplemented
        return MonetaryAmount(
            self._value * multiplier,
            self._currency,
        )

    def __truediv__(self, divisor: Decimal) -> "MonetaryAmount":
        if not isinstance(divisor, Decimal):
            return NotImplemented
        if divisor == 0:
            raise ValueError("Cannot divide by zero")
        return MonetaryAmount(
            self._value / divisor,
            self._currency,
        )

    def __repr__(self) -> str:
        return f"MonetaryAmount(value={self._value}, currency={self._currency})"

    def __str__(self) -> str:
        return f"${self._value} {self._currency}"
