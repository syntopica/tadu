from pathlib import Path

from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.named_tasks import named_tasks
from tadu.short_task_id import short_task_id
from tadu.short_task_ids import short_task_ids

TWIN = "t-00000001-0000-4000-9000-000000000001"


def test_ids_are_short_and_still_told_apart_in_every_folder(tmp_path: Path) -> None:
    todo = task_backlog(tmp_path, [sample_task(1), sample_task(2, "done")]) / ".tadu"
    assert short_task_ids(todo) == {sample_id(1): "t-00000001", sample_id(2): "t-00000002"}
    (todo / "archive" / "2025").mkdir(parents=True)
    (todo / "archive" / "2025" / f"{TWIN}.json").write_text("{}")
    short = short_task_ids(todo)
    assert short[sample_id(2)] == "t-00000002"
    assert (short[sample_id(1)], short[TWIN]) == ("t-00000001-0000-4000-8", TWIN[:22])


def test_a_task_without_a_file_keeps_its_id(tmp_path: Path) -> None:
    todo = task_backlog(tmp_path, [sample_task(1)]) / ".tadu"
    assert short_task_id(todo, sample_id(1)) == "t-00000001"
    assert short_task_id(todo, sample_id(9)) == sample_id(9)
    assert named_tasks(todo, (sample_id(1), sample_id(9))) == f"t-00000001, {sample_id(9)}"
    assert named_tasks(todo, ()) == ""
