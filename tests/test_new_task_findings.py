"""What a change is said to cause, and what it is not blamed for."""

import json
from datetime import date
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.new_task_findings import new_task_findings
from tadu.read_task_file import read_task_file
from tadu.task_backlog_findings import task_backlog_findings
from tadu.task_location import task_location

TODAY = date(2026, 11, 16)


def codes(root: Path, task: dict[str, object], old: dict[str, object] | None = None) -> list[str]:
    todo = root / ".tadu"
    before = read_task_file(task_location(todo, old)) if old else None
    return [f.code for f in new_task_findings(todo, (before, task), TODAY)]


@pytest.mark.parametrize(
    ("keys", "expected"),
    [
        ({}, []),
        ({"category": "nope", "type": "zzz", "milestone": "m1"}, ["J008", "J009", "J019"]),
        ({"queue": "ready", "kind": "later"}, ["J023"]),
        ({"priority": "untriaged"}, ["J010"]),
        ({"state": "blocked", "blocked_by": [sample_id(2)]}, ["J014"]),
        ({"blocked_by": [sample_id(3)]}, ["J015"]),
        ({"labels": ["direction"], "created_by": "agent:a"}, ["J024", "J025"]),
        ({"labels": ["auto-ready"], "parent": sample_id(3)}, ["J026"]),
    ],
)
def test_a_new_task_gets_what_doctor_says(
    tmp_path: Path, keys: dict[str, object], expected: list[str]
) -> None:
    others = [sample_task(2, "done"), sample_task(3)]
    root = task_backlog(tmp_path, others)
    task = sample_task(1) | keys
    assert codes(root, task) == expected
    task_backlog(tmp_path, [*others, task])
    name = task_location(root / ".tadu", task).name
    assert expected == [f.code for f in task_backlog_findings(root, TODAY) if name in f.path]


def test_what_the_task_had_before_is_not_repeated(tmp_path: Path) -> None:
    old = sample_task(1, category="nope")
    root = task_backlog(tmp_path, [old])
    assert codes(root, old | {"priority": "high"}, old) == []
    assert codes(root, old | {"type": "zzz"}, old) == ["J009"]


def test_an_invalid_old_file_does_not_stop_it(tmp_path: Path) -> None:
    old = sample_task(1, "in_progress", started="soon")
    root = task_backlog(tmp_path, [])
    path = task_location(root / ".tadu", old)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(old))
    assert codes(root, old | {"started": "2026-11-15", "type": "zzz"}, old) == ["J009"]
