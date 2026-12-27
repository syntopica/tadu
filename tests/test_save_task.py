import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.save_task import save_task
from tadu.task_command_error import TaskCommandError


def test_a_change_to_an_archived_task_leaves_it_in_the_archive(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [])
    file = root / ".tadu" / "archive" / "2020" / f"{sample_id(1)}.json"
    file.parent.mkdir(parents=True)
    file.write_text(json.dumps(sample_task(1, "done", closed="2020-01-01")))
    assert main(["set", sample_id(1), "result=Fixed.", "--root", str(root), "--write"]) == 0
    assert json.loads(file.read_text())["result"] == "Fixed."
    assert not list((root / ".tadu" / "closed").glob("*.json"))


@pytest.mark.parametrize("write", [(), ("--write",)])
def test_the_file_of_another_task_is_never_replaced(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], write: tuple[str, ...]
) -> None:
    root = task_backlog(tmp_path, [sample_task(2)])
    closed = root / ".tadu" / "closed" / f"{sample_id(2)}.json"
    closed.parent.mkdir()
    closed.write_text("not a task")
    task = root / ".tadu" / "open" / f"{sample_id(2)}.json"
    argv = ["close", str(root), "--id", sample_id(2), "--evidence", "e", *write]
    assert main(argv) == 2
    assert closed.read_text() == "not a task"
    assert task.exists()
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("write", [False, True])
def test_a_new_task_never_takes_the_place_of_a_file(tmp_path: Path, *, write: bool) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    before = (root / ".tadu" / "open" / f"{sample_id(1)}.json").read_text()
    with pytest.raises(TaskCommandError, match="already exists; nothing written"):
        save_task(root / ".tadu", {**sample_task(1), "title": "Other"}, None, write=write)
    assert (root / ".tadu" / "open" / f"{sample_id(1)}.json").read_text() == before
