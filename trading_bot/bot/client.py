from __future__ import annotations

import hashlib
import hmac
import logging
import time
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import json


LOGGER = logging.getLogger(__name__)
TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when Binance returns an API error or an invalid response."""


@dataclass(frozen=True)
class BinanceFuturesClient:
    api_key: str
    api_secret: str
    base_url: str = TESTNET_BASE_URL
    recv_window: int = 5000
    timeout: int = 15

    def create_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "timestamp": int(time.time() * 1000),
            "recvWindow": self.recv_window,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        return self._signed_request("POST", "/fapi/v1/order", params)

    def _signed_request(
        self,
        method: str,
        path: str,
        params: dict[str, Any],
    ) -> dict[str, Any]:
        signed_params = dict(params)
        signed_params["signature"] = self._signature(params)

        safe_params = self._redact(signed_params)
        LOGGER.info("API request | method=%s path=%s params=%s", method, path, safe_params)

        url = f"{self.base_url}{path}?{urlencode(signed_params)}"
        request = Request(url, method=method, headers={"X-MBX-APIKEY": self.api_key})

        try:
            with urlopen(request, timeout=self.timeout) as response:
                response_text = response.read().decode("utf-8").strip()
                status_code = response.status
        except HTTPError as exc:
            response_text = exc.read().decode("utf-8").strip()
            status_code = exc.code
        except URLError as exc:
            LOGGER.exception("Network error while calling Binance")
            raise BinanceClientError(f"Network error: {exc}") from exc

        LOGGER.info(
            "API response | status_code=%s body=%s",
            status_code,
            response_text,
        )

        try:
            payload = json.loads(response_text)
        except json.JSONDecodeError as exc:
            raise BinanceClientError(
                f"Binance returned a non-JSON response: {response_text}"
            ) from exc

        if status_code >= 400:
            message = payload.get("msg", "Unknown Binance API error")
            code = payload.get("code", status_code)
            raise BinanceClientError(f"Binance API error {code}: {message}")

        return payload

    def _signature(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    @staticmethod
    def _redact(params: dict[str, Any]) -> dict[str, Any]:
        redacted = dict(params)
        if "signature" in redacted:
            redacted["signature"] = "***"
        return redacted
