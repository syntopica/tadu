from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main


def test_a_todo_file_is_pointed_at_mark(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "TODO.md").write_text("# TODO\n\n- [ ] Fix it\n")
    assert main(["set", sample_id(1), "priority=high", "--root", str(tmp_path)]) == 2
    assert capsys.readouterr().err == (
        f"tadu set: {tmp_path}: a TODO.md backlog has no task files; tadu mark changes its items\n"
    )


def test_a_change_that_changes_nothing_leaves_the_file_alone(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    path = root / ".tadu" / "open" / f"{sample_id(1)}.json"
    path.write_text(f" {path.read_text()}")
    before = path.read_text()
    assert main(["set", sample_id(1), "priority=normal", "--root", str(root), "--write"]) == 0
    assert capsys.readouterr().out == f"tadu set: .tadu/open/{path.name}: nothing to change\n"
    assert path.read_text() == before
