import json
from pathlib import Path

from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main


def test_a_change_to_an_archived_task_leaves_it_in_the_archive(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [])
    file = root / ".tadu" / "archive" / "2020" / f"{sample_id(1)}.json"
    file.parent.mkdir(parents=True)
    file.write_text(json.dumps(sample_task(1, "done", closed="2020-01-01")))
    assert main(["set", sample_id(1), "result=Fixed.", "--root", str(root), "--write"]) == 0
    assert json.loads(file.read_text())["result"] == "Fixed."
    assert not list((root / ".tadu" / "closed").glob("*.json"))
