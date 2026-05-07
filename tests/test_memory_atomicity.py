from pathlib import Path

from agent.tools.memory_write import atomic_write_text


def test_atomic_write_replaces_entire_file(tmp_path):
    target = tmp_path / "memory" / "lessons.md"
    target.parent.mkdir(parents=True)
    target.write_text("old", encoding="utf-8")

    atomic_write_text(target, "new")

    assert target.read_text(encoding="utf-8") == "new"
    assert not list(target.parent.glob("*.tmp"))
