from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from agent.tools.memory_write import atomic_write_text

@dataclass(frozen=True)
class DrawdownResult:
    halted: bool
    drawdown: float
    message: str


def evaluate_drawdown(root: str | Path, current_equity: float, peak_equity: float) -> DrawdownResult:
    if peak_equity <= 0:
        raise ValueError("peak_equity must be positive")
    drawdown = current_equity / peak_equity - 1.0
    if drawdown < -0.05:
        path = Path(root) / "memory" / "locks" / "DRAWDOWN_HALT"
        atomic_write_text(path, f"drawdown={drawdown:.6f} current_equity={current_equity} peak_equity={peak_equity} ts={datetime.now(timezone.utc).isoformat()}\n")
        return DrawdownResult(True, drawdown, "drawdown halt written")
    return DrawdownResult(False, drawdown, "drawdown within limit")
