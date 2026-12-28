from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.sync_target_refusal import sync_target_refusal


def test_a_file_and_a_free_place(tmp_path: Path) -> None:
    assert sync_target_refusal(tmp_path / "AGENTS.md", tmp_path) is None
    (tmp_path / "AGENTS.md").touch()
    assert sync_target_refusal(tmp_path / "AGENTS.md", tmp_path) is None


def test_what_is_no_place_for_the_block(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "CLAUDE.md").symlink_to("gone.md")
    for name, why in (
        ("docs", "not a regular file"),
        ("CLAUDE.md", "not a regular file"),
        ("../x.md", "refusing to write outside"),
        ("TODO.md", "part of the backlog"),
    ):
        assert why in (sync_target_refusal(tmp_path / name, tmp_path) or "")


def test_neither_sync_nor_init_puts_the_block_in_a_task(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    config = root / ".tadu" / "tadu.json"
    before = config.read_bytes()
    (root / "AGENTS.md").symlink_to(Path(".tadu/tadu.json"))
    for command in ("sync", "init"):
        assert main([command, str(root), "--write"]) == 2
        assert "part of the backlog" in capsys.readouterr().err
    assert config.read_bytes() == before
