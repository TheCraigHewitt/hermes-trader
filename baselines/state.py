from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from agent.tools.memory_write import atomic_write_json

VALID_BASELINE = re.compile(r"^[a-z0-9_]+$")

def write_baseline_state(root: str | Path, name: str, state: dict[str, Any]) -> Path:
    if not VALID_BASELINE.fullmatch(name):
        raise ValueError("invalid baseline name")
    path = Path(root) / "memory" / "baselines" / f"{name}.json"
    atomic_write_json(path, state)
    return path
