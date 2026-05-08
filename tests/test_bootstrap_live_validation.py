from dataclasses import dataclass

import pytest

from bootstrap import initialize_synthetic_baselines, validate_alpaca_accounts


@dataclass
class FakeAccount:
    account_id: str
    equity: float
    cash: float = 0.0
    buying_power: float = 0.0
    currency: str = "USD"


class FakeClient:
    def __init__(self, account):
        self._account = account

    def account(self):
        return self._account


def full_env():
    return {
        "ALPACA_API_KEY": "hermes_key",
        "ALPACA_SECRET_KEY": "s",
        "ALPACA_BASE_URL": "https://paper-api.alpaca.markets",
        "ALPACA_PAPER_ACCOUNT_ID": "acct_h",
    }


def test_validate_alpaca_accounts_accepts_only_hermes_account():
    result = validate_alpaca_accounts(
        full_env(),
        client_factory=lambda api_key, secret, base_url: FakeClient(FakeAccount("acct_h", 10000.0)),
    )

    assert list(result) == ["hermes"]
    assert result["hermes"].account_id == "acct_h"


def test_validate_alpaca_accounts_rejects_hermes_account_id_mismatch():
    with pytest.raises(SystemExit) as exc:
        validate_alpaca_accounts(
            full_env(),
            client_factory=lambda api_key, secret, base_url: FakeClient(FakeAccount("wrong", 10000.0)),
        )

    assert "acct_h" in str(exc.value)


def test_validate_alpaca_accounts_rejects_hermes_equity_outside_one_percent_band():
    with pytest.raises(SystemExit) as exc:
        validate_alpaca_accounts(
            full_env(),
            client_factory=lambda api_key, secret, base_url: FakeClient(FakeAccount("acct_h", 9800.0)),
        )

    assert "$10,000" in str(exc.value)


class FakePriceFeed:
    def close(self, ticker):
        prices = {"SPY": 500.0, "AAPL": 200.0, "MSFT": 400.0}
        return prices[ticker]


def test_initialize_synthetic_baselines_uses_day_one_close_prices(tmp_path):
    universe = {
        "snapshot_date": "2026-05-07",
        "symbols": [
            {"ticker": "AAPL", "asset_class": "common_stock", "sector": "Technology"},
            {"ticker": "MSFT", "asset_class": "common_stock", "sector": "Technology"},
            {"ticker": "SPY", "asset_class": "benchmark_etf", "sector": "ETF"},
        ],
    }
    (tmp_path / "data").mkdir()
    import json
    (tmp_path / "data" / "universe.json").write_text(json.dumps(universe), encoding="utf-8")

    states = initialize_synthetic_baselines(tmp_path, price_feed=FakePriceFeed(), now="2026-05-19T08:30:00-04:00")

    spy = states["spy_buy_and_hold"]
    assert spy["synthetic"] is True
    assert spy["cash"] == 0.0
    assert spy["positions"] == [{"ticker": "SPY", "qty": 20.0, "price": 500.0, "market_value": 10000.0}]

    ew = states["equal_weight_sp500"]
    assert ew["synthetic"] is True
    assert ew["cash"] == 0.0
    assert {p["ticker"] for p in ew["positions"]} == {"AAPL", "MSFT"}

    quiver = states["naive_quiver_copy"]
    assert quiver["synthetic"] is True
    assert quiver["cash"] == 10000.0
    assert quiver["positions"] == []
    assert "first weekday after bootstrap" in quiver["last_action"]["summary"]
