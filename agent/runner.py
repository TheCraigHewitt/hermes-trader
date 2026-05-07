from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from agent.tools.memory_write import atomic_write_text

@dataclass(frozen=True)
class LoadedReflection:
    path: str
    content: str


def reconcile_closed_position_reflection(root: str | Path, ticker: str, entry_date: str, exit_date: str, content: str) -> Path:
    safe = ticker.upper().replace("/", "-")
    path = Path(root) / "memory" / "reflections" / f"{safe}-{entry_date}-{exit_date}.md"
    return atomic_write_text(path, content)


def preload_reflections_for_tickers(root: str | Path, tickers: list[str]) -> list[LoadedReflection]:
    reflections_dir = Path(root) / "memory" / "reflections"
    loaded: list[LoadedReflection] = []
    for ticker in {t.upper() for t in tickers}:
        for path in sorted(reflections_dir.glob(f"{ticker}-*.md")):
            loaded.append(LoadedReflection(str(path.relative_to(root)), path.read_text(encoding="utf-8")))
    return loaded
