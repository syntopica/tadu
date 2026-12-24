"""`next` and `ready` leave out the same held items, in both backlog formats."""

import json
from pathlib import Path

import pytest
from attention_repo import attention_repo
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main

AHEAD = "2999-01-01"
Capture = pytest.CaptureFixture[str]


def titles(command: str, root: Path, capsys: Capture) -> list[str]:
    assert main([command, str(root), "--json"]) == 0
    return sorted(json.loads(line)["title"] for line in capsys.readouterr().out.splitlines())


def named(number: int, title: str, **keys: object) -> dict[str, object]:
    return sample_task(number) | {"title": title} | keys


def test_a_task_backlog(tmp_path: Path, capsys: Capture) -> None:
    root = task_backlog(
        tmp_path,
        [
            named(1, "free"),
            named(2, "tomorrow", defer_until=AHEAD),
            named(3, "child of tomorrow", parent=sample_id(2)),
            named(4, "later", kind="later"),
            named(5, "child of later", parent=sample_id(4)),
            named(6, "grandchild of later", parent=sample_id(5)),
            named(7, "decision", kind="decision"),
            named(8, "after the decision", blocked_by=[sample_id(7)]),
            named(9, "waiting", kind="waiting"),
        ],
    )
    assert titles("ready", root, capsys) == ["decision", "free"]
    assert main(["next", str(root)]) == 0
    out, err = capsys.readouterr()
    assert out.count("\n") == 1
    assert "free" in out
    assert (
        "1 to decide, 1 waiting on another task, 3 under a deferred parent, 1 kept for later, "
        "1 waiting with no follow-up due, 1 not before a later date (`tadu inbox`" in err
    )


def test_a_todo_md_backlog(tmp_path: Path, capsys: Capture) -> None:
    items = (
        "- [ ] free\n\n"
        f"- [ ] tomorrow\n\n  Not before: {AHEAD}\n\n"
        "- [ ] decision\n\n  Kind: decision\n\n"
        "- [ ] waiting\n\n  Kind: waiting\n\n"
        "- [ ] later\n\n  Kind: later\n\n"
        "- [!] blocked\n"
    )
    root = attention_repo(tmp_path, items)
    assert titles("ready", root, capsys) == ["decision", "free"]
    assert titles("next", root, capsys) == ["free"]
