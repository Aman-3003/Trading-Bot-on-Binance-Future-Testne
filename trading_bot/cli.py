from __future__ import annotations

import argparse
import logging
import os
import sys

from bot.client import BinanceClientError, BinanceFuturesClient, TESTNET_BASE_URL
from bot.logging_config import LOG_FILE, setup_logging
from bot.orders import OrderRequest, extract_order_details, place_order
from bot.validators import (
    normalize_order_type,
    normalize_side,
    normalize_symbol,
    positive_decimal,
    validate_order_arguments,
)


LOGGER = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place orders on Binance USDT-M Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, type=normalize_symbol, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, type=normalize_side, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", type=normalize_order_type, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, type=positive_decimal, help="Order quantity")
    parser.add_argument("--price", type=positive_decimal, help="Required for LIMIT orders")
    parser.add_argument("--base-url", default=TESTNET_BASE_URL, help="Binance Futures Testnet base URL")
    return parser


def get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"{name} is required. Add it to .env or export it in your shell.")
    return value


def load_env_file(path: str = ".env") -> None:
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue

            key, value = stripped.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def print_section(title: str, values: dict[str, object]) -> None:
    print(f"\n{title}")
    print("-" * len(title))
    for key, value in values.items():
        print(f"{key}: {value}")


def main(argv: list[str] | None = None) -> int:
    load_env_file()
    setup_logging()

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        validate_order_arguments(args.order_type, args.price)
        api_key = get_required_env("BINANCE_API_KEY")
        api_secret = get_required_env("BINANCE_API_SECRET")

        order_request = OrderRequest(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        print_section("Order Request Summary", order_request.summary())

        client = BinanceFuturesClient(
            api_key=api_key,
            api_secret=api_secret,
            base_url=args.base_url,
        )
        response = place_order(client, order_request)

        print_section("Order Response Details", extract_order_details(response))
        print(f"\nSUCCESS: Order submitted. Full logs written to {LOG_FILE}")
        return 0
    except (ValueError, BinanceClientError) as exc:
        LOGGER.error("Order failed | error=%s", exc)
        print(f"\nFAILURE: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
