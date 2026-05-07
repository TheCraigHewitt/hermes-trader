from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

@dataclass(frozen=True)
class PlanRequirement:
    ok: bool
    reason: str = "ok"
    content: str = ""


def require_today_plan(root: str | Path, today: date) -> PlanRequirement:
    path = Path(root) / "memory" / "plans" / f"{today.isoformat()}-plan.md"
    if not path.exists():
        return PlanRequirement(False, f"missing required plan: {path}")
    return PlanRequirement(True, content=path.read_text(encoding="utf-8"))
