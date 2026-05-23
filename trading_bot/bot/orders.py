from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import validate_order_arguments


LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: str
    price: str | None = None

    def summary(self) -> dict[str, str | None]:
        return {
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": self.quantity,
            "price": self.price,
        }


def place_order(
    client: BinanceFuturesClient,
    order_request: OrderRequest,
) -> dict[str, Any]:
    validate_order_arguments(order_request.order_type, order_request.price)
    LOGGER.info("Placing order | request=%s", order_request.summary())

    response = client.create_order(
        symbol=order_request.symbol,
        side=order_request.side,
        order_type=order_request.order_type,
        quantity=order_request.quantity,
        price=order_request.price,
    )
    LOGGER.info("Order placed | order_id=%s status=%s", response.get("orderId"), response.get("status"))
    return response


def extract_order_details(response: dict[str, Any]) -> dict[str, Any]:
    return {
        "orderId": response.get("orderId"),
        "status": response.get("status"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice"),
    }
