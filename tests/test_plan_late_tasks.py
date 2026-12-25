from pathlib import Path

from legacy_backlog import legacy_backlog
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.backlog_move import BacklogMove
from tadu.plan_late_tasks import plan_late_tasks


def test_no_old_folder(tmp_path: Path) -> None:
    assert plan_late_tasks(tmp_path / "todo", tmp_path / ".tadu") == BacklogMove()


def test_new_equal_and_different_tasks(tmp_path: Path) -> None:
    late = [sample_task(1, title="Changed since"), sample_task(2), sample_task(3)]
    root = task_backlog(legacy_backlog(tmp_path, late), [sample_task(1, "done"), sample_task(2)])
    old, new = root / "todo", root / ".tadu"
    one, two, three = (f"{sample_id(number)}.json" for number in (1, 2, 3))
    assert plan_late_tasks(old, new) == BacklogMove(
        renames=((old / "open" / three, new / "open" / three),),
        drops=(old / "open" / two,),
        conflicts=(f"{old / 'open' / one} and {new / 'closed' / one} differ; keep one of them",),
    )
