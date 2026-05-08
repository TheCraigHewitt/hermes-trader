import json
from pathlib import Path

from guardrails.order_validator import OrderRequest, ValidationContext, validate_order_request


def write_universe(root: Path):
    data = {"snapshot_date": "2026-05-07", "symbols": [{"ticker": "AAPL", "sector": "Technology"}, {"ticker": "SPY", "sector": "ETF"}]}
    (root / "data").mkdir()
    (root / "data" / "universe.json").write_text(json.dumps(data), encoding="utf-8")


def ctx(tmp_path, **overrides):
    write_universe(tmp_path)
    base = dict(
        root=tmp_path, routine="market_open", caller="hermes", account_id="acct_h",
        hermes_account_id="acct_h",
        real_money="false", equity=10000.0, sector_exposure={}, open_positions=[],
    )
    base.update(overrides)
    return ValidationContext(**base)


def order(**overrides):
    base = dict(ticker="AAPL", side="buy", qty=1, notional=100.0, order_type="market", sector="Technology", trail_pct=10.0)
    base.update(overrides)
    return OrderRequest(**base)


def test_real_money_true_rejected_case_sensitive(tmp_path):
    result = validate_order_request(order(), ctx(tmp_path, real_money="True"))
    assert result.ok is False
    assert "REAL_MONEY" in result.reason


def test_hermes_account_id_mismatch_rejected(tmp_path):
    result = validate_order_request(order(), ctx(tmp_path, account_id="wrong"))
    assert result.ok is False
    assert "account" in result.reason.lower()


def test_baseline_caller_rejected_because_baselines_never_order(tmp_path):
    result = validate_order_request(order(ticker="SPY", sector="ETF"), ctx(tmp_path, caller="baseline:spy", account_id="acct_h"))
    assert result.ok is False
    assert "account" in result.reason.lower()


def test_baselines_tick_order_tool_rejected(tmp_path):
    result = validate_order_request(order(ticker="SPY", sector="ETF"), ctx(tmp_path, routine="baselines_tick"))
    assert result.ok is False
    assert "baselines_tick" in result.reason


def test_pre_market_order_tool_rejected(tmp_path):
    result = validate_order_request(order(), ctx(tmp_path, routine="pre_market"))
    assert result.ok is False
    assert "pre_market" in result.reason


def test_ticker_outside_universe_rejected(tmp_path):
    result = validate_order_request(order(ticker="TSLA"), ctx(tmp_path))
    assert result.ok is False
    assert "universe" in result.reason.lower()
