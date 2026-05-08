from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Literal


def parse_iso_datetime(value: str) -> datetime:
    """Parse an ISO-8601 timestamp and require an explicit timezone offset."""
    normalized = value.replace("Z", "+00:00")
    dt = datetime.fromisoformat(normalized)
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"timestamp must include timezone offset: {value}")
    return dt


def _serialize(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [_serialize(item) for item in value]
    if isinstance(value, dict):
        return {key: _serialize(item) for key, item in value.items()}
    return value


class SerializableDataclass:
    def to_dict(self) -> dict[str, Any]:
        return _serialize(asdict(self))


@dataclass(frozen=True)
class AccountSnapshot(SerializableDataclass):
    account_id: str
    equity: float
    cash: float
    buying_power: float
    currency: str = "USD"
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class PositionSnapshot(SerializableDataclass):
    ticker: str
    qty: float
    market_value: float
    avg_entry_price: float
    current_price: float
    unrealized_pnl: float
    sector: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class MarketClock(SerializableDataclass):
    is_open: bool
    timestamp: datetime
    next_open: datetime
    next_close: datetime
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class OrderResult(SerializableDataclass):
    order_id: str
    ticker: str
    side: Literal["buy", "sell"] | str
    qty: float
    status: str
    submitted_at: datetime
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class PriceQuote(SerializableDataclass):
    ticker: str
    bid: float | None
    ask: float | None
    last: float | None
    ts: datetime
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class PriceBar(SerializableDataclass):
    ticker: str
    ts: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EdgarFiling(SerializableDataclass):
    ticker: str
    cik: str
    form: str
    filed_at: datetime
    accession_number: str
    description: str
    url: str
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class CongressionalTrade(SerializableDataclass):
    ticker: str
    representative: str
    transaction_type: str
    disclosed_at: datetime
    transaction_date: datetime | None
    amount_range: str | None
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ThirteenFChange(SerializableDataclass):
    ticker: str
    fund_name: str
    report_date: datetime
    shares: float
    previous_shares: float | None
    percent_change: float | None
    market_value: float | None
    raw: dict[str, Any] = field(default_factory=dict)
