from __future__ import annotations

NAME = "spy_buy_and_hold"

def tick(*, root, account=None) -> dict:
    return {"name": NAME, "last_action": {"summary": "W1 scaffold no-op"}}
