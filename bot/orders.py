"""Order service for Binance Futures Testnet trading."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

from binance.client import Client
from binance.enums import SIDE_BUY, SIDE_SELL, TIME_IN_FORCE_GTC
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.validators import validate_price, validate_quantity, validate_symbol


@dataclass(frozen=True)
class OrderRequest:
    """Validated order payload sent to Binance."""

    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None = None


class OrderService:
    """Provide validated market and limit order placement methods."""

    def __init__(self, client: Client) -> None:
        """Initialize the order service with a Binance client."""
        self._client = client
        self._logger = logging.getLogger(__name__)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
    ) -> dict[str, Any]:
        """Place a validated Futures Testnet order."""
        try:
            request = self._build_request(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
            )
        except ValueError as exc:
            self._logger.error("Invalid order input: %s", exc)
            return {"success": False, "message": str(exc), "request": None}

        payload = {
            "symbol": request.symbol,
            "side": request.side,
            "type": request.order_type,
            "quantity": request.quantity,
        }
        if request.order_type == Client.FUTURE_ORDER_TYPE_LIMIT:
            payload["timeInForce"] = TIME_IN_FORCE_GTC
            payload["price"] = request.price

        self._logger.info("Submitting Binance Futures order request: %s", payload)

        try:
            response = self._client.futures_create_order(**payload)
            self._logger.info("Received Binance Futures order response: %s", response)
            return {
                "success": True,
                "message": "Order placed successfully.",
                "request": request.__dict__,
                "response": response,
                "details": self._extract_response_details(response),
            }
        except BinanceAPIException as exc:
            self._logger.error("Binance API error for payload %s: %s", payload, exc)
            return {
                "success": False,
                "message": f"Binance API error: {exc.message}",
                "request": request.__dict__,
                "response": None,
            }
        except BinanceRequestException as exc:
            self._logger.error("Network error for payload %s: %s", payload, exc)
            return {
                "success": False,
                "message": "Network failure while contacting Binance.",
                "request": request.__dict__,
                "response": None,
            }
        except Exception as exc:
            self._logger.exception("Unexpected order failure for payload %s: %s", payload, exc)
            return {
                "success": False,
                "message": "Unexpected error while placing order.",
                "request": request.__dict__,
                "response": None,
            }

    def _build_request(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None,
    ) -> OrderRequest:
        """Validate incoming order inputs and normalize them."""
        validated_symbol = validate_symbol(symbol)
        validated_side = self._validate_side(side)
        validated_order_type = self._validate_order_type(order_type)
        validated_quantity = validate_quantity(quantity)

        validated_price = None
        if validated_order_type == Client.FUTURE_ORDER_TYPE_LIMIT:
            if price is None:
                raise ValueError("Price is required for LIMIT orders.")
            validated_price = validate_price(price)
        elif price is not None:
            raise ValueError("Price should only be provided for LIMIT orders.")

        return OrderRequest(
            symbol=validated_symbol,
            side=validated_side,
            order_type=validated_order_type,
            quantity=validated_quantity,
            price=validated_price,
        )

    @staticmethod
    def _validate_side(side: str) -> str:
        """Validate and normalize the order side."""
        if not isinstance(side, str):
            raise ValueError("Side must be BUY or SELL.")

        normalized_side = side.strip().upper()
        if normalized_side not in {SIDE_BUY, SIDE_SELL}:
            raise ValueError("Side must be BUY or SELL.")
        return normalized_side

    @staticmethod
    def _validate_order_type(order_type: str) -> str:
        """Validate and normalize the order type."""
        if not isinstance(order_type, str):
            raise ValueError("Order type must be MARKET or LIMIT.")

        normalized_order_type = order_type.strip().upper()
        allowed_types = {
            Client.FUTURE_ORDER_TYPE_MARKET,
            Client.FUTURE_ORDER_TYPE_LIMIT,
        }
        if normalized_order_type not in allowed_types:
            raise ValueError("Order type must be MARKET or LIMIT.")
        return normalized_order_type

    @classmethod
    def _extract_response_details(cls, response: dict[str, Any]) -> dict[str, Any]:
        """Return the response fields highlighted by the CLI."""
        executed_qty = response.get("executedQty")
        avg_price = response.get("avgPrice")

        if cls._is_zero_like(avg_price) and executed_qty is not None:
            cum_quote = response.get("cumQuote")
            avg_price = cls._calculate_average_price(cum_quote, executed_qty)

        return {
            "orderId": response.get("orderId"),
            "status": response.get("status"),
            "executedQty": executed_qty,
            "avgPrice": avg_price,
        }

    @staticmethod
    def _is_zero_like(value: Any) -> bool:
        """Return True when a Binance numeric field is effectively zero."""
        if value in (None, "", 0, 0.0, "0", "0.0", "0.00000000"):
            return True
        return False

    @staticmethod
    def _calculate_average_price(
        cumulative_quote: Any,
        executed_quantity: Any,
    ) -> str | None:
        """Calculate average price from cumulative quote and executed quantity."""
        try:
            cum_quote_decimal = Decimal(str(cumulative_quote))
            executed_qty_decimal = Decimal(str(executed_quantity))
        except (InvalidOperation, TypeError, ValueError):
            return None

        if executed_qty_decimal == 0:
            return None

        return format(cum_quote_decimal / executed_qty_decimal, "f")
