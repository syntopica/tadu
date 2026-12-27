"""A direction is a goal a person set: an agent neither makes one nor is given one as work."""

from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main

GOAL = sample_task(1, labels=["direction"], done_when=["`true` passes"], title="Goal")


def test_ready_and_next_leave_it_out(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    child = sample_task(2, parent=sample_id(1), title="Child")
    root = str(task_backlog(tmp_path, [GOAL, child]))
    printed = []
    for command in ("ready", "next"):
        assert main([command, root]) == 0
        printed.append(capsys.readouterr())
        assert "Child" in printed[-1].out
        assert "Goal" not in printed[-1].out
    assert "1 directions a person set" in printed[-1].err


def test_a_label_of_todo_md_is_a_free_word(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "TODO.md").write_text("- [ ] Goal\n\n  Labels: direction\n")
    assert main(["ready", str(tmp_path)]) == 0
    assert "Goal" in capsys.readouterr().out


def test_an_agent_cannot_claim_it_and_a_person_can(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = str(task_backlog(tmp_path, [GOAL]))
    claim = ["claim", sample_id(1), "--root", root, "--as"]
    assert main([*claim, "agent:claude", "--force"]) == 2
    assert "a goal a person set" in capsys.readouterr().err
    assert main([*claim, "ana"]) == 0


def test_an_agents_own_is_refused_before_the_write(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [sample_task(1, created_by="agent:claude")])
    added = ["add", str(root), "--title", "New", "--category", "core", "--label", "direction"]
    assert main([*added, "--created-by", "agent:claude", "--write"]) == 2
    assert main(["set", sample_id(1), "labels+=direction", "--root", str(root), "--write"]) == 2
    assert "only a person declares a direction" in capsys.readouterr().err
    assert len(list((root / ".tadu/open").glob("*.json"))) == 1
    assert main(["doctor", str(root)]) == 0


def test_one_that_already_is_can_still_be_changed(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [{**GOAL, "created_by": "agent:claude"}])
    assert main(["set", sample_id(1), "priority=high", "--root", str(root), "--write"]) == 0
