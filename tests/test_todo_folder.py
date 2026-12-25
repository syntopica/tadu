from pathlib import Path

from legacy_backlog import legacy_backlog
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.todo_folder import todo_folder


def test_a_repository_without_a_backlog_gets_the_new_folder(tmp_path: Path) -> None:
    assert todo_folder(tmp_path) == tmp_path / ".tadu"
    (tmp_path / "todo").mkdir()
    (tmp_path / "todo" / "index.html").write_text("a demo app")
    assert todo_folder(tmp_path) == tmp_path / ".tadu"


def test_the_folder_that_holds_the_backlog(tmp_path: Path) -> None:
    assert todo_folder(task_backlog(tmp_path / "new", [])) == tmp_path / "new" / ".tadu"
    old = legacy_backlog(tmp_path / "old", [sample_task(1)])
    assert todo_folder(old) == old / "todo"
    (old / "todo" / "tadu.json").unlink()
    assert todo_folder(old) == old / "todo"


def test_the_new_folder_wins_over_an_old_one(tmp_path: Path) -> None:
    root = task_backlog(legacy_backlog(tmp_path, []), [])
    assert todo_folder(root) == root / ".tadu"
