from __future__ import annotations

from copy import deepcopy
from typing import Any

NAME = "naive_quiver_copy"
STARTING_EQUITY = 10_000.0
SLIPPAGE_BPS = 10
"""Naive-Quiver synthetic fills use next trading day's open plus 10 bps."""


def initial_state(*, now: str, starting_equity: float = STARTING_EQUITY) -> dict[str, Any]:
    return {
        "as_of": now,
        "name": NAME,
        "synthetic": True,
        "starting_equity": starting_equity,
        "current_equity": starting_equity,
        "cash": starting_equity,
        "equity_history": [],
        "positions": [],
        "last_action": {"ts": now, "summary": "initialized in cash; begins mirroring Quiver first weekday after bootstrap"},
    }


def tick(*, prior_state: dict[str, Any], price_feed, now: str, quiver_feed=None, **_: Any) -> dict[str, Any]:
    state = deepcopy(prior_state)
    if quiver_feed is not None and not state.get("positions") and float(state.get("cash", 0.0)) > 0:
        buys = list(quiver_feed.buys())
        if buys:
            total_weight = sum(float(item.get("weight", 1.0)) for item in buys) or 1.0
            cash = float(state.get("cash", 0.0))
            positions = []
            spent = 0.0
            for item in buys:
                ticker = item["ticker"]
                allocation = cash * float(item.get("weight", 1.0)) / total_weight
                open_price = float(price_feed.open(ticker))
                fill_price = open_price * (1 + SLIPPAGE_BPS / 10_000)
                qty = allocation / fill_price
                market_value = qty * fill_price
                positions.append({"ticker": ticker, "qty": qty, "price": fill_price, "market_value": market_value})
                spent += market_value
            state["positions"] = positions
            state["cash"] = max(0.0, cash - spent)
            state["last_action"] = {"ts": now, "summary": f"synthetic Quiver mirror fill at next open + {SLIPPAGE_BPS} bps"}
    positions = []
    market_value = 0.0
    for position in state.get("positions", []):
        price = float(price_feed.close(position["ticker"])) if hasattr(price_feed, "close") else float(position["price"])
        value = float(position["qty"]) * price
        positions.append({**position, "market_value": value})
        market_value += value
    cash = float(state.get("cash", 0.0))
    equity = cash + market_value
    state.update({"as_of": now, "synthetic": True, "cash": cash, "positions": positions, "current_equity": equity})
    state.setdefault("equity_history", []).append({"ts": now, "equity": equity})
    return state
