from __future__ import annotations

import argparse
import os
from datetime import date, datetime, timezone
from pathlib import Path

from agent.tools.memory_write import atomic_write_json, atomic_write_text, append_jsonl, write_plan
from adapters.alpaca import AlpacaClient
from adapters.types import AccountSnapshot
from baselines import equal_weight_sp500, naive_quiver_copy, spy_buy_and_hold

REQUIRED_ENV = [
    "ANTHROPIC_API_KEY", "ALPACA_API_KEY", "ALPACA_SECRET_KEY", "ALPACA_BASE_URL", "ALPACA_PAPER_ACCOUNT_ID",
    "QUIVERQUANT_API_KEY", "WHALEWISDOM_API_KEY", "REAL_MONEY", "DASHBOARD_BUCKET_URL", "DASHBOARD_WRITE_KEY",
]


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def load_env(root: Path) -> dict[str, str]:
    values = parse_env_file(root / ".env")
    for key in REQUIRED_ENV:
        if os.getenv(key) is not None:
            values[key] = os.environ[key]
    return values


def validate_env(values: dict[str, str]) -> list[str]:
    errors = [key for key in REQUIRED_ENV if not values.get(key)]
    if values.get("REAL_MONEY") != "false":
        errors.append('REAL_MONEY must be literal "false"')
    return errors


def validate_alpaca_accounts(values: dict[str, str], *, client_factory=None) -> dict[str, AccountSnapshot]:
    """Verify the single live Alpaca paper account used by Hermes.

    Baselines are synthetic equity curves and must never validate or call
    broker-backed Alpaca accounts.
    """
    factory = client_factory or (lambda api_key, secret, base_url: AlpacaClient(api_key, secret, base_url=base_url))
    client = factory(values["ALPACA_API_KEY"], values["ALPACA_SECRET_KEY"], values["ALPACA_BASE_URL"])
    snapshot = client.account()
    expected = values["ALPACA_PAPER_ACCOUNT_ID"]
    if snapshot.account_id != expected:
        raise SystemExit(f"hermes Alpaca account mismatch: expected {expected}, got {snapshot.account_id}")
    if not 9900.0 <= snapshot.equity <= 10100.0:
        raise SystemExit(f"Hermes account equity must be $10,000 ± 1%; got ${snapshot.equity:,.2f}")
    return {"hermes": snapshot}


def _sp500_stock_tickers(root: Path) -> list[str]:
    import json

    data = json.loads((root / "data" / "universe.json").read_text(encoding="utf-8"))
    return [
        item["ticker"]
        for item in data.get("symbols", [])
        if item.get("asset_class") == "common_stock" or (item.get("asset_class") is None and item.get("ticker") not in {"XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "SPY"})
    ]


def initialize_synthetic_baselines(root: Path, *, price_feed, now: str) -> dict[str, dict]:
    """Initialize deterministic, broker-free baseline states from day-1 closes."""
    tickers = _sp500_stock_tickers(root)
    states = {
        "spy_buy_and_hold": spy_buy_and_hold.initial_state(price_feed=price_feed, now=now),
        "equal_weight_sp500": equal_weight_sp500.initial_state(tickers=tickers, price_feed=price_feed, now=now),
        "naive_quiver_copy": naive_quiver_copy.initial_state(now=now),
    }
    for name, state in states.items():
        atomic_write_json(root / "memory" / "baselines" / f"{name}.json", state)
    return states


def already_bootstrapped(root: Path) -> bool:
    return (root / "memory" / ".bootstrapped").exists()


def bootstrap(root: Path, *, skip_external: bool = False, today: date | None = None, price_feed=None) -> str:
    if already_bootstrapped(root):
        return "already bootstrapped — refusing to overwrite"
    values = load_env(root)
    errors = validate_env(values)
    if errors and not skip_external:
        raise SystemExit("Missing/invalid env: " + ", ".join(errors))
    account_snapshots = None
    if not skip_external:
        account_snapshots = validate_alpaca_accounts(values)
    today = today or date.today()
    now = datetime.now(timezone.utc).isoformat()
    write_plan(root, today, "## Read in memory\n- Bootstrap seed.\n\n## Overnight catalysts\n- None — observation day.\n\n## Intended trades\n- (none — observation day)\n\n## Watchlist\n- None.\n\n## What would change my mind by 09:35\n- Nothing; bootstrap observation day.\n")
    positions_state = {"as_of": now, "equity": 10000.0, "cash": 10000.0, "positions": []}
    if account_snapshots is not None:
        hermes_account = account_snapshots["hermes"]
        positions_state["equity"] = hermes_account.equity
        positions_state["cash"] = hermes_account.cash
    atomic_write_json(root / "memory" / "positions.json", positions_state)
    if price_feed is not None:
        initialize_synthetic_baselines(root, price_feed=price_feed, now=now)
    else:
        for name in ["spy_buy_and_hold", "equal_weight_sp500", "naive_quiver_copy"]:
            cash = 10000.0 if name == "naive_quiver_copy" else 0.0
            atomic_write_json(root / "memory" / "baselines" / f"{name}.json", {
                "as_of": now,
                "name": name,
                "synthetic": True,
                "starting_equity": 10000.0,
                "current_equity": 10000.0,
                "cash": cash,
                "equity_history": [],
                "positions": [],
                "last_action": {"ts": now, "summary": "initialized by bootstrap without price feed"},
            })
    append_jsonl(root / "memory" / "cost.jsonl", {"ts": now, "routine": "bootstrap", "model": None, "input_tokens": 0, "output_tokens": 0, "usd": 0})
    append_jsonl(root / "memory" / "equity_peaks.jsonl", {"ts": now, "equity": 10000.0})
    atomic_write_text(root / "memory" / ".bootstrapped", now + "\n")
    return "bootstrapped"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-external", action="store_true", help="W1/test mode: skip live Alpaca/env checks")
    args = parser.parse_args()
    print(bootstrap(Path.cwd(), skip_external=args.skip_external))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
