import json
from pathlib import Path

import pytest

from baselines.naive_quiver_copy import SLIPPAGE_BPS, tick as quiver_tick
from baselines.spy_buy_and_hold import tick as spy_tick
from baselines.state import write_baseline_state


class FakePriceFeed:
    def __init__(self):
        self.closes = {"SPY": 500.0, "AAPL": 200.2}
        self.opens = {"AAPL": 200.0}

    def close(self, ticker):
        return self.closes[ticker]

    def open(self, ticker):
        return self.opens[ticker]


class FakeQuiverFeed:
    def buys(self):
        return [{"ticker": "AAPL", "weight": 1.0}]


def test_baseline_state_write_stays_inside_own_file(tmp_path):
    path = write_baseline_state(tmp_path, "spy_buy_and_hold", {"name": "spy_buy_and_hold", "synthetic": True, "cash": 0})
    assert path == tmp_path / "memory" / "baselines" / "spy_buy_and_hold.json"
    assert path.exists()


def test_reject_path_traversal_for_baseline_state(tmp_path):
    with pytest.raises(ValueError):
        write_baseline_state(tmp_path, "../evil", {})


def test_baseline_ticks_do_not_call_alpaca(monkeypatch):
    import adapters.alpaca as alpaca

    def explode(*args, **kwargs):
        raise AssertionError("baselines must not call Alpaca")

    monkeypatch.setattr(alpaca, "AlpacaClient", explode)

    prior = {
        "name": "spy_buy_and_hold",
        "synthetic": True,
        "cash": 0.0,
        "positions": [{"ticker": "SPY", "qty": 20.0, "price": 500.0, "market_value": 10000.0}],
        "equity_history": [],
    }

    state = spy_tick(prior_state=prior, price_feed=FakePriceFeed(), now="2026-05-20T16:00:00-04:00")

    assert state["synthetic"] is True
    assert state["current_equity"] == 10000.0


def test_naive_quiver_uses_next_open_plus_10_bps_slippage():
    prior = {"name": "naive_quiver_copy", "synthetic": True, "cash": 10000.0, "positions": [], "equity_history": []}

    state = quiver_tick(prior_state=prior, price_feed=FakePriceFeed(), quiver_feed=FakeQuiverFeed(), now="2026-05-20T09:31:00-04:00")

    fill_price = 200.0 * (1 + SLIPPAGE_BPS / 10_000)
    assert SLIPPAGE_BPS == 10
    assert state["positions"][0]["price"] == fill_price
    assert state["cash"] == 0.0
