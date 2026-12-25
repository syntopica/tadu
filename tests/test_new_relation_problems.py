"""set and close never add a relation to the task itself or a blocked_by cycle."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main

ONE, TWO, THREE = sample_id(1), sample_id(2), sample_id(3)


@pytest.mark.parametrize("change", ["blocked_by+=", "related+=", "parent=", "discovered_from="])
def test_a_relation_to_the_task_itself_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], change: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    assert main(["set", ONE, f"{change}{ONE}", "--root", str(root), "--write"]) == 2
    key = change.rstrip("+=")
    assert f"{key} points to the task itself" in capsys.readouterr().err
    assert main(["doctor", str(root)]) == 0


@pytest.mark.parametrize("option", ["--duplicate-of", "--superseded-by"])
def test_a_task_is_not_closed_in_favour_of_itself(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], option: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    assert main(["close", str(root), "--id", ONE, option, ONE, "--write"]) == 2
    assert "points to the task itself" in capsys.readouterr().err
    assert (root / ".tadu" / "open" / f"{ONE}.json").exists()


def test_a_change_that_closes_a_cycle_is_refused_and_names_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    tasks = [sample_task(1), sample_task(2, blocked_by=[THREE]), sample_task(3, blocked_by=[ONE])]
    root = task_backlog(tmp_path, tasks)
    assert main(["set", ONE, f"blocked_by+={TWO}", "--root", str(root)]) == 2
    assert f"blocked_by cycle: {ONE} -> {TWO} -> {THREE} -> {ONE}" in capsys.readouterr().err
    assert main(["set", TWO, f"blocked_by+={ONE}", "--root", str(root), "--write"]) == 0
    assert main(["doctor", str(root)]) == 0


def test_a_cycle_already_there_does_not_stop_other_changes(tmp_path: Path) -> None:
    tasks = [sample_task(1, blocked_by=[TWO]), sample_task(2, blocked_by=[ONE]), sample_task(3)]
    root = task_backlog(tmp_path, tasks)
    change = ["set", ONE, f"blocked_by+={THREE}", "priority=high", "--root", str(root), "--write"]
    assert main(change) == 0
    assert main(["close", str(root), "--id", ONE, "--evidence", "ok", "--write"]) == 0
    closed = json.loads((root / ".tadu" / "closed" / f"{ONE}.json").read_text())
    assert closed["blocked_by"] == [TWO, THREE]
