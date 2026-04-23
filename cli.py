"""CLI entrypoint for the Binance Futures Testnet bot."""

from __future__ import annotations

import argparse
import logging
import sys
from typing import Any

from dotenv import load_dotenv

from bot.client import BinanceClient
from bot.logging_config import configure_logging
from bot.orders import OrderService


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(
        description="Place Binance Futures Testnet USDT-M orders."
    )
    parser.add_argument("symbol", help="Trading symbol, for example BTCUSDT")
    parser.add_argument("side", help="Order side: BUY or SELL")
    parser.add_argument("order_type", help="Order type: MARKET or LIMIT")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument(
        "--price",
        type=float,
        help="Limit price. Required only when order_type is LIMIT.",
    )
    return parser


def print_order_summary(request: dict[str, Any] | None) -> None:
    """Print a readable order request summary."""
    print("Order Request Summary")
    print(f"  Symbol: {request['symbol'] if request else 'N/A'}")
    print(f"  Side: {request['side'] if request else 'N/A'}")
    print(f"  Type: {request['order_type'] if request else 'N/A'}")
    print(f"  Quantity: {request['quantity'] if request else 'N/A'}")
    print(f"  Price: {request['price'] if request and request['price'] is not None else 'N/A'}")


def print_order_response(details: dict[str, Any] | None) -> None:
    """Print the response details highlighted by the spec."""
    print("Order Response Details")
    print(f"  orderId: {details.get('orderId') if details else 'N/A'}")
    print(f"  status: {details.get('status') if details else 'N/A'}")
    print(f"  executedQty: {details.get('executedQty') if details else 'N/A'}")
    print(f"  avgPrice: {details.get('avgPrice') if details else 'N/A'}")


def main() -> int:
    """Parse CLI arguments and place an order."""
    load_dotenv()
    configure_logging()
    logger = logging.getLogger(__name__)
    parser = build_parser()
    args = parser.parse_args()

    logger.info(
        "CLI invocation received: symbol=%s side=%s type=%s quantity=%s price=%s",
        args.symbol,
        args.side,
        args.order_type,
        args.quantity,
        args.price,
    )

    try:
        binance_client = BinanceClient()
        order_service = OrderService(binance_client.get_client())
        result = order_service.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except Exception as exc:
        logger.exception("Application failed before order submission: %s", exc)
        print("Success/Failure: FAILURE")
        print(f"Message: {exc}")
        return 1

    print_order_summary(result.get("request"))
    print_order_response(result.get("details"))

    if result.get("success"):
        print("Success/Failure: SUCCESS")
        print(f"Message: {result['message']}")
        return 0

    print("Success/Failure: FAILURE")
    print(f"Message: {result['message']}")
    return 1


if __name__ == "__main__":
    sys.exit(main())


