import pytest
from pathlib import Path

from baselines.state import write_baseline_state
from guardrails.order_validator import OrderRequest, ValidationContext, validate_order_request


def test_baseline_state_write_stays_inside_own_file(tmp_path):
    path = write_baseline_state(tmp_path, "spy_buy_and_hold", {"name": "spy_buy_and_hold"})
    assert path == tmp_path / "memory" / "baselines" / "spy_buy_and_hold.json"
    assert path.exists()


def test_reject_path_traversal_for_baseline_state(tmp_path):
    with pytest.raises(ValueError):
        write_baseline_state(tmp_path, "../evil", {})
