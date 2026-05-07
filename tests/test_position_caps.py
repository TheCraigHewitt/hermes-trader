import pytest

from guardrails.position_caps import AccountState, ExistingPosition, OrderIntent, validate_order


def base_state():
    return AccountState(equity=10000.0, positions=[], sector_exposure={})


@pytest.mark.parametrize("notional,ok", [(499.0, True), (500.0, True), (501.0, False)])
def test_per_trade_cap_boundary(notional, ok):
    result = validate_order(OrderIntent("AAPL", notional, "Technology"), base_state())
    assert result.ok is ok


@pytest.mark.parametrize("existing,order_notional,ok", [(2499.0, 1.0, True), (2500.0, 0.0, True), (2500.0, 1.0, False)])
def test_sector_cap_boundary(existing, order_notional, ok):
    state = AccountState(equity=10000.0, positions=[], sector_exposure={"Technology": existing})
    result = validate_order(OrderIntent("AAPL", order_notional, "Technology"), state)
    assert result.ok is ok


def test_position_count_cap_rejects_new_21st_position():
    state = AccountState(
        equity=10000.0,
        positions=[ExistingPosition(f"T{i}", 10.0, "Misc") for i in range(20)],
        sector_exposure={},
    )
    result = validate_order(OrderIntent("AAPL", 100.0, "Technology"), state)
    assert result.ok is False
    assert "20" in result.reason
