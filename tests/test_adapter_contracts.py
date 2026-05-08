from datetime import datetime
from zoneinfo import ZoneInfo

from adapters.types import (
    AccountSnapshot,
    MarketClock,
    OrderResult,
    PositionSnapshot,
    PriceBar,
    PriceQuote,
    parse_iso_datetime,
)


def test_parse_iso_datetime_requires_timezone():
    dt = parse_iso_datetime("2026-05-19T09:35:00-04:00")
    assert dt.tzinfo is not None
    assert dt.isoformat() == "2026-05-19T09:35:00-04:00"


def test_contracts_are_serializable_with_iso_timestamps():
    ts = datetime(2026, 5, 19, 9, 35, tzinfo=ZoneInfo("America/New_York"))
    account = AccountSnapshot(account_id="acct_h", equity=10000.0, cash=9000.0, buying_power=9000.0, currency="USD", raw={})
    position = PositionSnapshot(ticker="AAPL", qty=2.0, market_value=400.0, avg_entry_price=190.0, current_price=200.0, unrealized_pnl=20.0, sector="Technology", raw={})
    quote = PriceQuote(ticker="AAPL", bid=199.5, ask=200.5, last=200.0, ts=ts, raw={})
    bar = PriceBar(ticker="AAPL", ts=ts, open=190.0, high=201.0, low=189.0, close=200.0, volume=12345, raw={})
    clock = MarketClock(is_open=True, timestamp=ts, next_open=ts, next_close=ts, raw={})
    order = OrderResult(order_id="ord_1", ticker="AAPL", side="buy", qty=2.0, status="accepted", submitted_at=ts, raw={})

    assert account.to_dict()["equity"] == 10000.0
    assert position.to_dict()["ticker"] == "AAPL"
    assert quote.to_dict()["ts"] == ts.isoformat()
    assert bar.to_dict()["close"] == 200.0
    assert clock.to_dict()["next_open"] == ts.isoformat()
    assert order.to_dict()["order_id"] == "ord_1"
