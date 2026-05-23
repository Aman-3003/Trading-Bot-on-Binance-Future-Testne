from __future__ import annotations

import argparse
from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(value: str) -> str:
    symbol = value.strip().upper()
    if not symbol:
        raise argparse.ArgumentTypeError("symbol is required")
    if not symbol.endswith("USDT"):
        raise argparse.ArgumentTypeError("only USDT-M symbols are supported, e.g. BTCUSDT")
    if not symbol.isalnum():
        raise argparse.ArgumentTypeError("symbol must contain only letters and numbers")
    return symbol


def normalize_side(value: str) -> str:
    side = value.strip().upper()
    if side not in VALID_SIDES:
        raise argparse.ArgumentTypeError("side must be BUY or SELL")
    return side


def normalize_order_type(value: str) -> str:
    order_type = value.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise argparse.ArgumentTypeError("order type must be MARKET or LIMIT")
    return order_type


def positive_decimal(value: str) -> str:
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("value must be a valid decimal number") from exc

    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be greater than zero")
    return format(parsed.normalize(), "f")


def validate_order_arguments(order_type: str, price: str | None) -> None:
    if order_type == "LIMIT" and price is None:
        raise ValueError("price is required for LIMIT orders")
    if order_type == "MARKET" and price is not None:
        raise ValueError("price is only valid for LIMIT orders")
