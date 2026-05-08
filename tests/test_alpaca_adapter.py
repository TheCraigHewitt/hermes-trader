import json
from urllib.error import HTTPError

import pytest

from adapters.alpaca import AlpacaClient, AlpacaError


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class FakeOpener:
    def __init__(self, payloads):
        self.payloads = list(payloads)
        self.requests = []

    def __call__(self, request, timeout=30):
        self.requests.append(request)
        payload = self.payloads.pop(0)
        if isinstance(payload, Exception):
            raise payload
        return FakeResponse(payload)


def test_alpaca_account_maps_http_payload_to_snapshot():
    opener = FakeOpener([
        {"id": "acct_h", "equity": "10000.50", "cash": "9000.25", "buying_power": "9000.25", "currency": "USD"}
    ])
    client = AlpacaClient("key", "secret", base_url="https://paper-api.alpaca.markets", opener=opener)

    account = client.account()

    assert account.account_id == "acct_h"
    assert account.equity == 10000.50
    assert opener.requests[0].full_url == "https://paper-api.alpaca.markets/v2/account"
    headers = {key.lower(): value for key, value in opener.requests[0].headers.items()}
    assert headers["apca-api-key-id"] == "key"


def test_alpaca_clock_maps_market_times():
    opener = FakeOpener([
        {
            "is_open": False,
            "timestamp": "2026-05-19T08:30:00-04:00",
            "next_open": "2026-05-19T09:30:00-04:00",
            "next_close": "2026-05-19T16:00:00-04:00",
        }
    ])
    client = AlpacaClient("key", "secret", opener=opener)

    clock = client.clock()

    assert clock.is_open is False
    assert clock.next_open.isoformat() == "2026-05-19T09:30:00-04:00"


def test_alpaca_submit_order_posts_json_body():
    opener = FakeOpener([
        {"id": "ord_1", "symbol": "AAPL", "side": "buy", "qty": "2", "status": "accepted", "submitted_at": "2026-05-19T09:36:00-04:00"}
    ])
    client = AlpacaClient("key", "secret", opener=opener)

    result = client.submit_order(ticker="AAPL", qty=2, side="buy", order_type="market", trail_percent=10)

    assert result.order_id == "ord_1"
    request = opener.requests[0]
    assert request.get_method() == "POST"
    body = json.loads(request.data.decode("utf-8"))
    assert body == {"symbol": "AAPL", "qty": "2", "side": "buy", "type": "market", "time_in_force": "day", "trail_percent": "10"}


def test_alpaca_http_error_becomes_adapter_error():
    opener = FakeOpener([HTTPError("https://example.test", 403, "Forbidden", hdrs=None, fp=None)])
    client = AlpacaClient("key", "secret", opener=opener)

    with pytest.raises(AlpacaError) as exc:
        client.account()

    assert "403" in str(exc.value)
