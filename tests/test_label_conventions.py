"""doctor on the labels `direction` and `auto-ready`."""

from datetime import date
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.task_backlog_findings import task_backlog_findings

COMMAND = ["Run `make check`."]
DIRECTION = sample_task(1, labels=["direction"], created_by="ana", done_when=COMMAND)
CHILD = sample_task(2, labels=["auto-ready"], parent=sample_id(1), done_when=COMMAND)


def findings(tmp_path: Path, *tasks: dict[str, object]) -> list[tuple[str, str, str]]:
    root = task_backlog(tmp_path, list(tasks))
    found = task_backlog_findings(root, date(2026, 11, 16))
    return [(f.code, f.severity, f.message) for f in found if f.code.startswith("J")]


def test_a_direction_and_its_child_that_follow_the_rules_are_clean(tmp_path: Path) -> None:
    unsigned = {k: v for k, v in DIRECTION.items() if k != "created_by"}
    assert findings(tmp_path / "signed", DIRECTION, CHILD) == []
    assert findings(tmp_path / "unsigned", unsigned, CHILD) == []


def test_a_direction_an_agent_made_is_an_error(tmp_path: Path) -> None:
    message = "direction made by agent:scout: only a person declares a direction"
    made = DIRECTION | {"created_by": "agent:scout"}
    assert findings(tmp_path, made) == [("J024", "error", message)]


def test_a_direction_without_done_when_is_a_warning(tmp_path: Path) -> None:
    vague = {k: v for k, v in DIRECTION.items() if k != "done_when"}
    assert findings(tmp_path, vague) == [("J025", "warning", "direction has no done_when")]


def test_closed_tasks_are_not_judged(tmp_path: Path) -> None:
    made = sample_task(1, "done", labels=["direction"], created_by="agent:scout")
    assert findings(tmp_path, made, sample_task(2, "done", labels=["auto-ready"])) == []


@pytest.mark.parametrize(
    "parent",
    [
        sample_task(1, done_when=COMMAND),
        sample_task(1, "done", labels=["direction"], done_when=COMMAND),
        DIRECTION | {"kind": "later"},
    ],
)
def test_the_parent_must_be_an_open_direction(tmp_path: Path, parent: dict[str, object]) -> None:
    message = "auto-ready but its parent is not an open direction"
    assert findings(tmp_path, parent, CHILD) == [("J026", "warning", message)]


@pytest.mark.parametrize(
    ("line", "enough"),
    [
        ("It works.", False),
        ("Run `` then.", False),
        ("Run ` ` then.", False),
        ("Run `pytest.", False),
        ("```", False),
        ("``pytest``", True),
        ("`pytest`", True),
    ],
)
def test_done_when_needs_a_backticked_command(tmp_path: Path, line: str, *, enough: bool) -> None:
    found = findings(tmp_path, DIRECTION, CHILD | {"done_when": ["Intro.", line]})
    message = "auto-ready but done_when has no backticked command"
    assert found == ([] if enough else [("J026", "warning", message)])


def test_one_finding_gives_both_reasons(tmp_path: Path) -> None:
    alone = sample_task(2, labels=["auto-ready"])
    message = "auto-ready but it has no parent; done_when has no backticked command"
    assert findings(tmp_path, alone) == [("J026", "warning", message)]


def test_a_missing_parent_is_reported_once(tmp_path: Path) -> None:
    assert [code for code, _, _ in findings(tmp_path, CHILD)] == ["J012"]
