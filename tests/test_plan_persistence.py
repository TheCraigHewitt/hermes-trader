from datetime import date

from agent.tools.memory_write import write_plan
from agent.tools.memory_read import read_today_plan
from routines.market_open import require_today_plan


def test_plan_written_by_pre_market_is_readable_by_market_open(tmp_path):
    write_plan(tmp_path, date(2026, 5, 19), "## Intended trades\n- none")
    assert "Intended trades" in read_today_plan(tmp_path, date(2026, 5, 19))


def test_missing_plan_blocks_market_open(tmp_path):
    result = require_today_plan(tmp_path, date(2026, 5, 19))
    assert result.ok is False
    assert "missing" in result.reason.lower()
