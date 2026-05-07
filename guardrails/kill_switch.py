from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

LOCK_ORDER = ("PAUSE", "DRAWDOWN_HALT", "COST_HALT")

@dataclass(frozen=True)
class HaltResult:
    halted: bool
    lock_name: str | None = None
    message: str = ""


def check_halt(root: str | Path) -> HaltResult:
    locks = Path(root) / "memory" / "locks"
    for name in LOCK_ORDER:
        path = locks / name
        if path.exists():
            stat = path.stat()
            return HaltResult(True, name, f"{name} present; mtime={stat.st_mtime}; size={stat.st_size}")
    return HaltResult(False, None, "no halt locks present")
