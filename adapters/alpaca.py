from __future__ import annotations

import json
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from adapters.types import AccountSnapshot, MarketClock, OrderResult, PositionSnapshot, parse_iso_datetime


class AlpacaError(RuntimeError):
    """Raised when Alpaca returns an error or an invalid payload."""


class AlpacaClient:
    """Small Alpaca Trading API wrapper for paper-trading account operations.

    The client intentionally uses the Python standard library so deploys remain
    simple on a fresh VPS. Tests inject an opener to avoid live network calls.
    """

    def __init__(
        self,
        api_key: str,
        secret_key: str,
        *,
        base_url: str = "https://paper-api.alpaca.markets",
        opener: Callable[..., Any] | None = None,
        timeout: int = 30,
    ) -> None:
        self.api_key = api_key
        self.secret_key = secret_key
        self.base_url = base_url.rstrip("/")
        self.opener = opener or urlopen
        self.timeout = timeout

    def account(self) -> AccountSnapshot:
        payload = self._request("GET", "/v2/account")
        return AccountSnapshot(
            account_id=str(payload["id"]),
            equity=float(payload["equity"]),
            cash=float(payload["cash"]),
            buying_power=float(payload.get("buying_power", payload["cash"])),
            currency=str(payload.get("currency", "USD")),
            raw=payload,
        )

    def clock(self) -> MarketClock:
        payload = self._request("GET", "/v2/clock")
        return MarketClock(
            is_open=bool(payload["is_open"]),
            timestamp=parse_iso_datetime(payload["timestamp"]),
            next_open=parse_iso_datetime(payload["next_open"]),
            next_close=parse_iso_datetime(payload["next_close"]),
            raw=payload,
        )

    def positions(self) -> list[PositionSnapshot]:
        payload = self._request("GET", "/v2/positions")
        positions: list[PositionSnapshot] = []
        for item in payload:
            positions.append(
                PositionSnapshot(
                    ticker=str(item["symbol"]),
                    qty=float(item["qty"]),
                    market_value=float(item.get("market_value", 0)),
                    avg_entry_price=float(item.get("avg_entry_price", 0)),
                    current_price=float(item.get("current_price", 0)),
                    unrealized_pnl=float(item.get("unrealized_pl", item.get("unrealized_pnl", 0))),
                    raw=item,
                )
            )
        return positions

    def submit_order(
        self,
        *,
        ticker: str,
        qty: float,
        side: str,
        order_type: str,
        time_in_force: str = "day",
        limit_price: float | None = None,
        trail_percent: float | None = None,
    ) -> OrderResult:
        body: dict[str, str] = {
            "symbol": ticker,
            "qty": _format_number(qty),
            "side": side,
            "type": order_type,
            "time_in_force": time_in_force,
        }
        if limit_price is not None:
            body["limit_price"] = _format_number(limit_price)
        if trail_percent is not None:
            body["trail_percent"] = _format_number(trail_percent)
        payload = self._request("POST", "/v2/orders", body)
        return OrderResult(
            order_id=str(payload["id"]),
            ticker=str(payload.get("symbol", ticker)),
            side=str(payload.get("side", side)),
            qty=float(payload.get("qty", qty)),
            status=str(payload["status"]),
            submitted_at=parse_iso_datetime(payload["submitted_at"]),
            raw=payload,
        )

    def cancel_order(self, order_id: str) -> None:
        self._request("DELETE", f"/v2/orders/{order_id}")

    def _request(self, method: str, path: str, body: dict[str, Any] | None = None, query: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}{path}"
        if query:
            url = f"{url}?{urlencode(query)}"
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = Request(url, data=data, method=method)
        request.add_header("APCA-API-KEY-ID", self.api_key)
        request.add_header("APCA-API-SECRET-KEY", self.secret_key)
        if body is not None:
            request.add_header("Content-Type", "application/json")
        try:
            with self.opener(request, timeout=self.timeout) as response:
                raw = response.read()
        except HTTPError as exc:
            raise AlpacaError(f"Alpaca HTTP error {exc.code}: {exc.reason}") from exc
        except URLError as exc:
            raise AlpacaError(f"Alpaca network error: {exc.reason}") from exc
        if not raw:
            return None
        try:
            return json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise AlpacaError("Alpaca returned non-JSON response") from exc


def _format_number(value: float) -> str:
    number = float(value)
    if number.is_integer():
        return str(int(number))
    return str(number)
