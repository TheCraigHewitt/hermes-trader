from __future__ import annotations

import argparse
import os
from datetime import date, datetime, timezone
from pathlib import Path

from agent.tools.memory_write import atomic_write_json, atomic_write_text, append_jsonl, write_plan
from adapters.alpaca import AlpacaClient
from adapters.types import AccountSnapshot

REQUIRED_ENV = [
    "ANTHROPIC_API_KEY", "ALPACA_API_KEY", "ALPACA_SECRET_KEY", "ALPACA_BASE_URL", "ALPACA_PAPER_ACCOUNT_ID",
    "ALPACA_API_KEY_BASELINE_SPY", "ALPACA_SECRET_KEY_BASELINE_SPY", "ALPACA_PAPER_ACCOUNT_ID_BASELINE_SPY",
    "ALPACA_API_KEY_BASELINE_EW", "ALPACA_SECRET_KEY_BASELINE_EW", "ALPACA_PAPER_ACCOUNT_ID_BASELINE_EW",
    "ALPACA_API_KEY_BASELINE_QUIVER", "ALPACA_SECRET_KEY_BASELINE_QUIVER", "ALPACA_PAPER_ACCOUNT_ID_BASELINE_QUIVER",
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
    """Verify live Alpaca paper accounts match configured IDs.

    This is dependency-injected for tests so CI never needs real credentials.
    The Hermes account must start at $10,000 ± 1% per the build spec.
    """
    factory = client_factory or (lambda api_key, secret, base_url: AlpacaClient(api_key, secret, base_url=base_url))
    base_url = values["ALPACA_BASE_URL"]
    specs = {
        "hermes": ("ALPACA_API_KEY", "ALPACA_SECRET_KEY", "ALPACA_PAPER_ACCOUNT_ID"),
        "baseline_spy": ("ALPACA_API_KEY_BASELINE_SPY", "ALPACA_SECRET_KEY_BASELINE_SPY", "ALPACA_PAPER_ACCOUNT_ID_BASELINE_SPY"),
        "baseline_ew": ("ALPACA_API_KEY_BASELINE_EW", "ALPACA_SECRET_KEY_BASELINE_EW", "ALPACA_PAPER_ACCOUNT_ID_BASELINE_EW"),
        "baseline_quiver": ("ALPACA_API_KEY_BASELINE_QUIVER", "ALPACA_SECRET_KEY_BASELINE_QUIVER", "ALPACA_PAPER_ACCOUNT_ID_BASELINE_QUIVER"),
    }
    snapshots: dict[str, AccountSnapshot] = {}
    for label, (key_name, secret_name, account_id_name) in specs.items():
        client = factory(values[key_name], values[secret_name], base_url)
        snapshot = client.account()
        expected = values[account_id_name]
        if snapshot.account_id != expected:
            raise SystemExit(f"{label} Alpaca account mismatch: expected {expected}, got {snapshot.account_id}")
        snapshots[label] = snapshot
    hermes_equity = snapshots["hermes"].equity
    if not 9900.0 <= hermes_equity <= 10100.0:
        raise SystemExit(f"Hermes account equity must be $10,000 ± 1%; got ${hermes_equity:,.2f}")
    return snapshots


def already_bootstrapped(root: Path) -> bool:
    return (root / "memory" / ".bootstrapped").exists()


def bootstrap(root: Path, *, skip_external: bool = False, today: date | None = None) -> str:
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
    for name in ["spy_buy_and_hold", "equal_weight_sp500", "naive_quiver_copy"]:
        atomic_write_json(root / "memory" / "baselines" / f"{name}.json", {
            "as_of": now,
            "name": name,
            "starting_equity": 10000.0,
            "current_equity": 10000.0,
            "equity_history": [],
            "positions": [],
            "last_action": {"ts": now, "summary": "initialized by bootstrap"},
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
