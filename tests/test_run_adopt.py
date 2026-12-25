import json
from dataclasses import replace
from pathlib import Path

import pytest
from adopt_argv import adopt_argv
from git_repo import commit, git
from sample_task import sample_id, sample_task
from source_workspace import source_workspace

import tadu.publish_adoption
from tadu.cli import main
from tadu.history_error import HistoryError
from tadu.linked_task import LinkedTask
from tadu.operation_tools import operation_tools
from tadu.operations import OPERATIONS
from tadu.publish_link import publish_link

ITEM: dict[str, object] = {
    "state": "open",
    "revision": "r1",
    "title": "Quote",
    "parts": ["Send it", "Call Ana"],
}


def test_a_new_task_and_its_link(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    argv = [*adopt_argv(work), "--category", "sales"]
    assert main(argv) == 0
    assert work.links() == ()
    assert work.open_tasks("shop") == []
    assert "Send it" in capsys.readouterr().out
    assert main([*argv, "--write"]) == 0
    (link,), (task,) = work.links(), work.open_tasks("shop")
    mark = task["links"][0]  # type: ignore[index]
    assert (link.source, link.revision) == ("mail:a", "r1")
    assert link.tasks == (LinkedTask("shop", str(task["id"]), mark),)
    assert mark.startswith("urn:uuid:")
    assert "Quote" not in json.dumps(task)


def test_an_existing_task_after_a_crash(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})

    def crash(*_: object) -> None:
        msg = "the link was not published: git push to origin failed"
        raise HistoryError(msg)

    with monkeypatch.context() as patch:
        patch.setattr(tadu.publish_adoption, "publish_link", crash)
        assert main([*adopt_argv(work), "--write"]) == 2
    (task,) = work.open_tasks("shop")
    err = capsys.readouterr().err
    assert f"--task {task['id']}" in err
    assert "may push to that branch" in err
    assert "--dry-run` in the workspace" not in err
    assert work.links() == ()
    assert main([*adopt_argv(work, task=str(task["id"])), "--write"]) == 0
    (link,), (again,) = work.links(), work.open_tasks("shop")
    assert link.tasks[0].task == task["id"]
    assert link.tasks[0].mark in again["links"]  # type: ignore[operator]


def test_adopting_again_adds_the_task_and_arms_the_link(tmp_path: Path) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    assert main([*adopt_argv(work), "--write"]) == 0
    state = work.provider / "state.json"
    state.write_text(state.read_text().replace('"r1"', '"r2"'))
    assert main([*adopt_argv(work, "blog"), "--write"]) == 0
    (link,) = work.links()
    assert link.revision == "r2"
    assert [task.repository for task in link.tasks] == ["shop", "blog"]


def test_the_same_task_again_only_stores_the_revision(tmp_path: Path) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    work.push_task("shop", sample_task(1))
    argv = [*adopt_argv(work, task=sample_id(1)), "--write"]
    assert main(argv) == 0
    (first,) = work.links()
    state = work.provider / "state.json"
    state.write_text(state.read_text().replace('"r1"', '"r2"'))
    assert main(argv) == 0
    (link,), (task,) = work.links(), work.open_tasks("shop")
    assert (link.name, link.tasks, link.revision) == (first.name, first.tasks, "r2")
    assert task["links"] == [first.tasks[0].mark]


def test_a_released_source_starts_a_new_link(tmp_path: Path) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    assert main([*adopt_argv(work), "--write"]) == 0
    (old,) = work.links()
    publish_link(work.root, lambda _: replace(old, released="2025-03-04"), "Release")
    assert main([*adopt_argv(work, "blog"), "--write"]) == 0
    links = {link.name: link for link in work.links()}
    assert links[old.name].released == "2025-03-04"
    (new,) = [link for link in links.values() if link.released is None]
    assert [task.repository for task in new.tasks] == ["blog"]


def test_an_invalid_link_file_stops_it(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    commit(work.root, {"source-links/README": "links\n"}, "Readme")
    git(work.root, "push", "-q", "origin", "main")
    assert main([*adopt_argv(work), "--write"]) == 2
    assert "README" in capsys.readouterr().err
    assert work.open_tasks("shop") == []


def test_every_add_option_reaches_the_task(tmp_path: Path) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    work.push_task("shop", sample_task(1))
    work.push_task("shop", sample_task(2))
    config = work.repositories["shop"] / ".tadu" / "tadu.json"
    config.write_text(
        json.dumps({"tadu": 2, "categories": {"sales": "Sales"}, "milestones": {"m1": "One"}})
    )
    options = {
        "--category": "sales",
        "--type": "feature",
        "--priority": "high",
        "--kind": "task",
        "--milestone": "m1",
        "--due": "2025-05-01",
        "--defer-until": "2025-04-01",
        "--check-on": "2025-04-02",
        "--not-before": "2025-04-01",
        "--assignee": "agent:bo",
        "--label": "quote",
        "--queue": "ready",
        "--estimate": "30",
        "--parent": sample_id(1),
        "--discovered-from": sample_id(1),
        "--created-by": "agent:ana",
        "--blocked-by": sample_id(2),
        "--related": sample_id(1),
        "--note": "From a mail",
        "--done-when": "Sent",
        "--link": "https://example.com/1",
    }
    flags = [part for pair in options.items() for part in pair]
    assert main([*adopt_argv(work), *flags, "--write"]) == 0
    (task,) = [t for t in work.open_tasks("shop") if t["title"] == "Prepare the quote"]
    expected = {
        "category": "sales",
        "type": "feature",
        "priority": "high",
        "kind": "task",
        "milestone": "m1",
        "due": "2025-05-01",
        "defer_until": "2025-04-01",
        "check_on": "2025-04-02",
        "assignees": ["agent:bo"],
        "labels": ["quote"],
        "queue": "ready",
        "estimate": 30,
        "parent": sample_id(1),
        "discovered_from": sample_id(1),
        "created_by": "agent:ana",
        "blocked_by": [sample_id(2)],
        "related": [sample_id(1)],
        "notes": ["From a mail"],
        "done_when": ["Sent"],
        "state": "blocked",
    }
    assert {key: task[key] for key in expected} == expected
    assert task["links"][0] == "https://example.com/1"  # type: ignore[index]


def test_a_task_that_names_the_source_is_refused_as_a_tool() -> None:
    names = list(operation_tools("admin"))
    assert "adopt" not in OPERATIONS
    assert not [name for name in names if "adopt" in name]
