from dataclasses import dataclass

import pytest

from bootstrap import validate_alpaca_accounts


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
        "ALPACA_API_KEY_BASELINE_SPY": "spy_key",
        "ALPACA_SECRET_KEY_BASELINE_SPY": "s",
        "ALPACA_PAPER_ACCOUNT_ID_BASELINE_SPY": "acct_spy",
        "ALPACA_API_KEY_BASELINE_EW": "ew_key",
        "ALPACA_SECRET_KEY_BASELINE_EW": "s",
        "ALPACA_PAPER_ACCOUNT_ID_BASELINE_EW": "acct_ew",
        "ALPACA_API_KEY_BASELINE_QUIVER": "quiver_key",
        "ALPACA_SECRET_KEY_BASELINE_QUIVER": "s",
        "ALPACA_PAPER_ACCOUNT_ID_BASELINE_QUIVER": "acct_quiver",
    }


def test_validate_alpaca_accounts_accepts_expected_ids_and_10k_equity():
    accounts = {
        "hermes_key": FakeAccount("acct_h", 10000.0),
        "spy_key": FakeAccount("acct_spy", 10000.0),
        "ew_key": FakeAccount("acct_ew", 10000.0),
        "quiver_key": FakeAccount("acct_quiver", 10000.0),
    }

    result = validate_alpaca_accounts(full_env(), client_factory=lambda api_key, secret, base_url: FakeClient(accounts[api_key]))

    assert result["hermes"].account_id == "acct_h"
    assert result["baseline_spy"].account_id == "acct_spy"


def test_validate_alpaca_accounts_rejects_hermes_account_id_mismatch():
    accounts = {
        "hermes_key": FakeAccount("wrong", 10000.0),
        "spy_key": FakeAccount("acct_spy", 10000.0),
        "ew_key": FakeAccount("acct_ew", 10000.0),
        "quiver_key": FakeAccount("acct_quiver", 10000.0),
    }

    with pytest.raises(SystemExit) as exc:
        validate_alpaca_accounts(full_env(), client_factory=lambda api_key, secret, base_url: FakeClient(accounts[api_key]))

    assert "acct_h" in str(exc.value)


def test_validate_alpaca_accounts_rejects_hermes_equity_outside_one_percent_band():
    accounts = {
        "hermes_key": FakeAccount("acct_h", 9800.0),
        "spy_key": FakeAccount("acct_spy", 10000.0),
        "ew_key": FakeAccount("acct_ew", 10000.0),
        "quiver_key": FakeAccount("acct_quiver", 10000.0),
    }

    with pytest.raises(SystemExit) as exc:
        validate_alpaca_accounts(full_env(), client_factory=lambda api_key, secret, base_url: FakeClient(accounts[api_key]))

    assert "$10,000" in str(exc.value)
