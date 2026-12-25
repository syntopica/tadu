from pathlib import Path

from legacy_backlog import legacy_backlog
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.backlog_move import BacklogMove
from tadu.plan_backlog_move import plan_backlog_move


def test_nothing_to_move(tmp_path: Path) -> None:
    (tmp_path / "TODO_HISTORY_INDEX.jsonl").write_text("{}\n")
    assert plan_backlog_move(tmp_path) == BacklogMove()
    assert plan_backlog_move(task_backlog(tmp_path / "new", [])) == BacklogMove()


def test_the_whole_folder_and_the_index(tmp_path: Path) -> None:
    root = legacy_backlog(tmp_path, [sample_task(1)])
    index = root / "TODO_HISTORY_INDEX.jsonl"
    index.write_text("{}\n")
    folder = (root / "todo", root / ".tadu")
    assert plan_backlog_move(root).renames == (
        folder,
        (index, root / ".tadu" / "history-index.jsonl"),
    )


def test_what_came_back_to_the_old_folder(tmp_path: Path) -> None:
    root = task_backlog(legacy_backlog(tmp_path, [sample_task(1)]), [])
    plan = plan_backlog_move(root)
    assert len(plan.renames) == 1
    assert plan.drops == (root / "todo" / "tadu.json",)
