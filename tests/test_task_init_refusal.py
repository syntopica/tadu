from pathlib import Path

from tadu.task_init_refusal import task_init_refusal


def test_a_free_place(tmp_path: Path) -> None:
    assert task_init_refusal(tmp_path) is None


def test_what_a_backlog_cannot_replace(tmp_path: Path) -> None:
    (tmp_path / "file").mkdir()
    (tmp_path / "file" / ".tadu").touch()
    assert "not a regular file" in (task_init_refusal(tmp_path / "file") or "")
    (tmp_path / "link").mkdir()
    (tmp_path / "link" / ".tadu").symlink_to(tmp_path)
    assert ".tadu is a symbolic link" in (task_init_refusal(tmp_path / "link") or "")
    (tmp_path / "TODO.md").touch()
    assert "run tadu migrate" in (task_init_refusal(tmp_path) or "")
