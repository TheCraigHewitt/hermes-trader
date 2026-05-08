from pathlib import Path


def test_env_example_defaults_real_money_false():
    text = Path(".env.example").read_text(encoding="utf-8")
    assert "REAL_MONEY=false" in text


def test_env_example_has_no_baseline_alpaca_credentials():
    text = Path(".env.example").read_text(encoding="utf-8")
    assert "ALPACA_API_KEY_BASELINE" not in text
    assert "ALPACA_PAPER_ACCOUNT_ID_BASELINE" not in text
    assert "REAL_MONEY=true" not in text
