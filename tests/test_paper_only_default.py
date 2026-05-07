from pathlib import Path


def test_env_example_defaults_real_money_false():
    text = Path(".env.example").read_text(encoding="utf-8")
    assert "REAL_MONEY=false" in text
    assert "REAL_MONEY=true" not in text
