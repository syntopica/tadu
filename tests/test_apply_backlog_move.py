from pathlib import Path

from legacy_backlog import legacy_backlog
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.apply_backlog_move import apply_backlog_move
from tadu.plan_backlog_move import plan_backlog_move


def files(folder: Path) -> dict[str, bytes]:
    """Every file under the folder, by its path in it."""
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file()
    }


def test_the_folder_moves_whole(tmp_path: Path) -> None:
    root = legacy_backlog(tmp_path, [sample_task(1), sample_task(2, "done")])
    (root / "todo" / "notes.md").write_text("not a task\n")
    before = files(root / "todo")
    apply_backlog_move(root, plan_backlog_move(root))
    assert files(root / ".tadu") == before
    assert not (root / "todo").exists()
    assert not plan_backlog_move(root)


def test_late_tasks_join_and_other_files_stay(tmp_path: Path) -> None:
    root = task_backlog(
        legacy_backlog(tmp_path, [sample_task(1), sample_task(2, "done")]), [sample_task(1)]
    )
    (root / "todo" / "closed" / "notes.md").write_text("not a task\n")
    apply_backlog_move(root, plan_backlog_move(root))
    assert len([*(root / ".tadu").rglob("t-*.json")]) == 2
    assert [*files(root / "todo")] == ["closed/notes.md"]
