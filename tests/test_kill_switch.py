from pathlib import Path

from guardrails.kill_switch import check_halt


def test_pause_file_makes_cycle_exit_before_work(tmp_path):
    lock = tmp_path / "memory" / "locks" / "PAUSE"
    lock.parent.mkdir(parents=True)
    lock.write_text("operator pause", encoding="utf-8")

    result = check_halt(tmp_path)

    assert result.halted is True
    assert result.lock_name == "PAUSE"
    assert "PAUSE" in result.message


def test_drawdown_halt_file_makes_cycle_exit_before_work(tmp_path):
    lock = tmp_path / "memory" / "locks" / "DRAWDOWN_HALT"
    lock.parent.mkdir(parents=True)
    lock.write_text("halt", encoding="utf-8")

    result = check_halt(tmp_path)

    assert result.halted is True
    assert result.lock_name == "DRAWDOWN_HALT"
