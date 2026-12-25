"""A task file that does not hold the task its name says is never written over another."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main


def files(root: Path) -> dict[Path, bytes]:
    return {path: path.read_bytes() for path in root.rglob("*.json")}


@pytest.mark.parametrize("held", [sample_id(2), ""], ids=["another task", "a number"])
@pytest.mark.parametrize(
    "argv",
    [
        ["set", sample_id(1), "priority=low", "--root"],
        ["claim", sample_id(1), "--as", "ana", "--root"],
        ["reopen", sample_id(1), "--reason", "again", "--root"],
        ["close", "--id", sample_id(1), "--evidence", "e"],
        ["close", "--match", "Task 1", "--evidence", "e"],
        ["mark", "--id", sample_id(1), "--priority", "high"],
    ],
    ids=["set", "claim", "reopen", "close", "match", "mark"],
)
def test_an_id_that_is_not_the_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: list[str], held: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1), sample_task(2)])
    path = root / f".tadu/open/{sample_id(1)}.json"
    task = json.loads(path.read_text())
    path.write_text(json.dumps({**task, "id": held or 7}))
    before = files(root)
    assert main([*argv, str(root), "--write"]) == 2
    assert f"{path.name}: holds the id" in capsys.readouterr().err
    assert files(root) == before


@pytest.mark.parametrize("lacking", ["state", "closed"])
def test_a_closed_task_without_a_key_it_needs(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], lacking: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1, "done")])
    path = root / f".tadu/closed/{sample_id(1)}.json"
    task = json.loads(path.read_text())
    del task[lacking]
    path.write_text(json.dumps(task))
    assert main(["claim", sample_id(1), "--as", "ana", "--root", str(root)]) == 2
    assert "tadu reopen t-00000001" in capsys.readouterr().err
    assert main(["reopen", sample_id(1), "--reason", "again", "--root", str(root), "--write"]) == 0
    reopened = (root / f".tadu/open/{sample_id(1)}.json").read_text()
    assert (
        "- Was closed, closed 20" if lacking == "state" else "- Was done, closed on a"
    ) in reopened
