from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from guardrails.position_caps import AccountState, ExistingPosition, OrderIntent, ValidationResult, validate_order

ORDER_ROUTINES = {"market_open", "risk_check", "baselines_tick", "bootstrap"}

@dataclass(frozen=True)
class OrderRequest:
    ticker: str
    side: str
    qty: float
    notional: float
    order_type: str
    sector: str
    trail_pct: float | None = None

@dataclass(frozen=True)
class ValidationContext:
    root: Path
    routine: str
    caller: str
    account_id: str
    hermes_account_id: str
    baseline_account_ids: dict[str, str] = field(default_factory=dict)
    real_money: str = "false"
    equity: float = 0.0
    sector_exposure: dict[str, float] = field(default_factory=dict)
    open_positions: list[ExistingPosition] = field(default_factory=list)


def _load_universe(root: Path) -> dict[str, str]:
    data = json.loads((root / "data" / "universe.json").read_text(encoding="utf-8"))
    symbols = data.get("symbols", [])
    return {item["ticker"]: item.get("sector", "Unknown") for item in symbols}


def _account_matches(ctx: ValidationContext) -> bool:
    if ctx.caller == "hermes":
        return ctx.account_id == ctx.hermes_account_id
    if ctx.caller.startswith("baseline:"):
        name = ctx.caller.split(":", 1)[1]
        return ctx.account_id == ctx.baseline_account_ids.get(name)
    return False


def validate_order_request(order: OrderRequest, ctx: ValidationContext) -> ValidationResult:
    if ctx.real_money != "false":
        return ValidationResult(False, 'REAL_MONEY must be the literal string "false"')
    if not _account_matches(ctx):
        return ValidationResult(False, "account ID does not match calling context")
    if ctx.routine not in ORDER_ROUTINES:
        return ValidationResult(False, f"{ctx.routine} is not allowed to submit orders")
    universe = _load_universe(Path(ctx.root))
    if order.ticker not in universe:
        return ValidationResult(False, "ticker outside locked universe")
    if order.side.lower() == "buy" and order.trail_pct is None and ctx.caller == "hermes":
        return ValidationResult(False, "trailing stop required on every Hermes entry")
    if order.trail_pct is not None and order.trail_pct > 15.0:
        return ValidationResult(False, "trailing stop cannot be wider than 15%")
    return validate_order(OrderIntent(order.ticker, order.notional, universe[order.ticker]), AccountState(ctx.equity, ctx.open_positions, ctx.sector_exposure))
