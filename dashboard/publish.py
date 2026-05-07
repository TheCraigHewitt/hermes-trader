from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

def build_state(root: str | Path) -> dict:
    root = Path(root)
    return {
        "as_of": datetime.now(timezone.utc).isoformat(),
        "hermes": {"equity": 0, "equity_history": [], "positions": [], "recent_trades": []},
        "baselines": [],
        "guards": {
            "pause_file_present": (root / "memory" / "locks" / "PAUSE").exists(),
            "drawdown_halt_present": (root / "memory" / "locks" / "DRAWDOWN_HALT").exists(),
            "real_money_flag": False,
        },
    }

def main() -> int:
    root = Path.cwd()
    state = build_state(root)
    (root / "dashboard" / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
