from pathlib import Path
import json
import os


def test_universe_contains_sp500_plus_sector_etfs():
    data = json.loads(Path("data/universe.json").read_text(encoding="utf-8"))
    tickers = {item["ticker"] for item in data["symbols"]}
    sector_etfs = {"XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"}

    assert data["snapshot_date"]
    assert sector_etfs.issubset(tickers)
    assert len(tickers) >= 500 + len(sector_etfs)
    assert all("sector" in item and item["sector"] for item in data["symbols"])


def test_deploy_install_script_exists_and_is_executable():
    path = Path("deploy/install.sh")

    assert path.exists()
    assert os.access(path, os.X_OK)
    text = path.read_text(encoding="utf-8")
    assert "uv sync" in text
    assert "systemctl --user enable --now" in text
    assert "hermes-pre-market.timer" in text
    assert "hermes-dashboard-publish.timer" in text


def test_systemd_timers_use_new_york_timezone():
    timer_text = "\n".join(p.read_text(encoding="utf-8") for p in Path("deploy/systemd").glob("*.timer"))
    assert "America/New_York" in timer_text
    assert "Mon..Fri *-*-* 09:35:00 America/New_York" in timer_text
