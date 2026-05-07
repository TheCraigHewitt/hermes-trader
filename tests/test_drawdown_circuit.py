from pathlib import Path

from guardrails.drawdown_circuit import evaluate_drawdown


def test_no_halt_at_minus_4_99_percent(tmp_path):
    result = evaluate_drawdown(tmp_path, current_equity=9501.0, peak_equity=10000.0)
    assert result.halted is False
    assert not (tmp_path / "memory" / "locks" / "DRAWDOWN_HALT").exists()


def test_halt_written_at_minus_5_01_percent(tmp_path):
    result = evaluate_drawdown(tmp_path, current_equity=9499.0, peak_equity=10000.0)
    assert result.halted is True
    assert (tmp_path / "memory" / "locks" / "DRAWDOWN_HALT").exists()
