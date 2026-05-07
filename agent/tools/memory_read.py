from __future__ import annotations

from datetime import date
from pathlib import Path


def read_file(root: str | Path, relative_path: str) -> str:
    path = Path(root) / relative_path
    return path.read_text(encoding="utf-8")


def read_today_plan(root: str | Path, plan_date: date) -> str:
    path = Path(root) / "memory" / "plans" / f"{plan_date.isoformat()}-plan.md"
    return path.read_text(encoding="utf-8")


def read_memory_bundle(root: str | Path) -> dict[str, str]:
    base = Path(root) / "memory"
    bundle = {}
    for name in ["strategy.md", "lessons.md", "positions.json"]:
        path = base / name
        bundle[name] = path.read_text(encoding="utf-8") if path.exists() else ""
    return bundle
