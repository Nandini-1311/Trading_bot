"""Validation helpers for order inputs."""

from __future__ import annotations

import math


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a trading symbol."""
    if not isinstance(symbol, str):
        raise ValueError("Symbol must be a non-empty alphanumeric value.")

    normalized_symbol = symbol.strip().upper()
    if not normalized_symbol:
        raise ValueError("Symbol must be a non-empty alphanumeric value.")
    if not normalized_symbol.isalnum():
        raise ValueError("Symbol must be a non-empty alphanumeric value.")
    return normalized_symbol


def validate_quantity(quantity: float) -> float:
    """Validate an order quantity."""
    if quantity is None:
        raise ValueError("Quantity must be greater than zero.")

    try:
        normalized_quantity = float(quantity)
    except (TypeError, ValueError) as exc:
        raise ValueError("Quantity must be greater than zero.") from exc

    if not math.isfinite(normalized_quantity) or normalized_quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    return normalized_quantity


def validate_price(price: float) -> float:
    """Validate a limit order price."""
    if price is None:
        raise ValueError("Price must be greater than zero.")

    try:
        normalized_price = float(price)
    except (TypeError, ValueError) as exc:
        raise ValueError("Price must be greater than zero.") from exc

    if not math.isfinite(normalized_price) or normalized_price <= 0:
        raise ValueError("Price must be greater than zero.")

    return normalized_price
