from __future__ import annotations

from dataclasses import dataclass, field

PER_TRADE_CAP = 0.05
SECTOR_CAP = 0.25
MAX_POSITIONS = 20

@dataclass(frozen=True)
class ExistingPosition:
    ticker: str
    notional: float
    sector: str

@dataclass(frozen=True)
class AccountState:
    equity: float
    positions: list[ExistingPosition] = field(default_factory=list)
    sector_exposure: dict[str, float] = field(default_factory=dict)

@dataclass(frozen=True)
class OrderIntent:
    ticker: str
    notional: float
    sector: str

@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    reason: str = "ok"


def validate_order(order: OrderIntent, account_state: AccountState) -> ValidationResult:
    if account_state.equity <= 0:
        return ValidationResult(False, "equity must be positive")
    if order.notional > account_state.equity * PER_TRADE_CAP:
        return ValidationResult(False, "per-trade notional exceeds 5% of equity")
    already_open = {p.ticker for p in account_state.positions}
    if order.ticker not in already_open and len(account_state.positions) >= MAX_POSITIONS:
        return ValidationResult(False, "max 20 open positions reached")
    projected = account_state.sector_exposure.get(order.sector, 0.0) + order.notional
    if projected > account_state.equity * SECTOR_CAP:
        return ValidationResult(False, "sector exposure exceeds 25% of equity")
    return ValidationResult(True)
