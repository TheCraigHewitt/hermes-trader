from __future__ import annotations

from copy import deepcopy
from typing import Any

NAME = "spy_buy_and_hold"
STARTING_EQUITY = 10_000.0


def initial_state(*, price_feed, now: str, starting_equity: float = STARTING_EQUITY) -> dict[str, Any]:
    close = float(price_feed.close("SPY"))
    qty = starting_equity / close
    return {
        "as_of": now,
        "name": NAME,
        "synthetic": True,
        "starting_equity": starting_equity,
        "current_equity": starting_equity,
        "cash": 0.0,
        "equity_history": [],
        "positions": [{"ticker": "SPY", "qty": qty, "price": close, "market_value": starting_equity}],
        "last_action": {"ts": now, "summary": "synthetic day-1 SPY buy-and-hold allocation at close"},
    }


def tick(*, prior_state: dict[str, Any], price_feed, now: str, **_: Any) -> dict[str, Any]:
    state = deepcopy(prior_state)
    positions = []
    market_value = 0.0
    for position in state.get("positions", []):
        price = float(price_feed.close(position["ticker"]))
        value = float(position["qty"]) * price
        positions.append({**position, "price": price, "market_value": value})
        market_value += value
    cash = float(state.get("cash", 0.0))
    equity = cash + market_value
    state.update({"as_of": now, "synthetic": True, "cash": cash, "positions": positions, "current_equity": equity})
    state.setdefault("equity_history", []).append({"ts": now, "equity": equity})
    state["last_action"] = {"ts": now, "summary": "synthetic mark-to-market; no broker orders"}
    return state
