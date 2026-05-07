from agent.runner import preload_reflections_for_tickers, reconcile_closed_position_reflection


def test_closing_position_writes_reflection_file(tmp_path):
    path = reconcile_closed_position_reflection(
        tmp_path, ticker="AAPL", entry_date="2026-05-22", exit_date="2026-06-04",
        content="## One-line lesson\n- Respect the stop."
    )
    assert path.name == "AAPL-2026-05-22-2026-06-04.md"
    assert path.exists()


def test_subsequent_cycle_preloads_same_ticker_reflection(tmp_path):
    reconcile_closed_position_reflection(tmp_path, "AAPL", "2026-05-22", "2026-06-04", "lesson")
    loaded = preload_reflections_for_tickers(tmp_path, ["AAPL"])
    assert len(loaded) == 1
    assert loaded[0].path.endswith("AAPL-2026-05-22-2026-06-04.md")
