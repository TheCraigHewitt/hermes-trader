from __future__ import annotations

NAME = "equal_weight_sp500"

def tick(*, root, account=None) -> dict:
    return {"name": NAME, "last_action": {"summary": "W1 scaffold no-op"}}
