import json
from pathlib import Path

import pytest
from git_repo import commit, git
from provider_requests import provider_requests
from push_link import push_link
from settle_argv import settle_argv
from settle_task import settle_task
from settle_workspace import settle_workspace
from source_state import source_state
from source_workspace import source_workspace

from tadu.cli import main


def test_a_workspace_not_in_auto_only_reports(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work = settle_workspace(tmp_path, auto=False)
    assert main(settle_argv(work, "--write")) == 1
    out = capsys.readouterr().out
    assert "mail:a: due:" in out
    assert "not in `auto`" in out
    assert source_state(work) == "open"
    assert [request["operation"] for request in provider_requests(work)] == ["get"]


def test_closed_but_not_pushed_waits(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    work = source_workspace(tmp_path, {"a": {"state": "open", "revision": "r1"}})
    task, linked = settle_task(1, state="pending")
    work.push_task("shop", task)
    push_link(work, "a", "mail:a", linked)
    shop = work.repositories["shop"]
    closed = json.dumps(settle_task(1)[0])
    name = f"{linked.task}.json"
    commit(shop, {f"todo/open/{name}": "", f"todo/closed/{name}": closed}, "Close")
    assert main(settle_argv(work, "--write")) == 0
    assert capsys.readouterr().out == ""
    assert main(settle_argv(work, "--write", "--json")) == 0
    assert json.loads(capsys.readouterr().out)["code"] == "waiting"
    assert source_state(work) == "open"


def test_one_failing_link_does_not_stop_the_others(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    items: dict[str, dict[str, object]] = {
        "a": {"state": "open"},
        "b": {"state": "open", "revision": "r1"},
    }
    work = source_workspace(tmp_path, items)
    for number, source_id in enumerate("ab", 1):
        task, linked = settle_task(number)
        work.push_task("shop", task)
        push_link(work, source_id, f"mail:{source_id}", linked)
    assert main(settle_argv(work, "--write")) == 1
    out = capsys.readouterr().out
    assert "mail:a: provider_failed: provider mail: an item without a valid revision" in out
    assert "mail:b: completed" in out
    assert (source_state(work, "a"), source_state(work, "b")) == ("open", "completed")


def test_what_cannot_be_read_stays_open(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    items: dict[str, dict[str, object]] = {
        i: {"state": "open", "revision": "r1"} for i in ("blog", "two", "empty", "fine")
    }
    work = source_workspace(tmp_path, items)
    for number, source_id, key in ((1, "blog", "blog"), (2, "two", "shop"), (3, "fine", "shop")):
        task, linked = settle_task(number, key)
        work.push_task(key, task)
        push_link(work, source_id, f"mail:{source_id}", linked)
        if source_id == "two":
            # a repository that cannot be fetched
            push_link(work, "two-again", "mail:two", linked)
            push_link(work, "gone", "gone:x", linked)
    empty = '{"version": 1, "source": "mail:empty", "revision": "r1", "tasks": []}'
    commit(work.root, {"source-links/empty.json": empty}, "Empty")
    git(work.root, "push", "-q", "origin", "main")
    git(work.repositories["blog"], "remote", "set-url", "origin", str(tmp_path / "gone"))
    assert main(settle_argv(work, "--write", "--json")) == 1
    rows = {r["source"]: r for r in map(json.loads, capsys.readouterr().out.splitlines())}
    codes = {source: (row["code"], row["person"]) for source, row in rows.items()}
    assert codes == {
        # an invalid file never stops the links of other sources
        "mail:fine": ("completed", False),
        "mail:blog": ("unreadable", True),
        "mail:two": ("invalid", True),
        "gone:x": ("provider_failed", True),
        "source-links/empty.json": ("invalid", True),
    }
    assert rows["mail:blog"]["detail"] == "blog: origin could not be reached"
    assert "two-again.json, two.json" in rows["mail:two"]["detail"]
    assert "keep one" in rows["mail:two"]["detail"]
    assert rows["source-links/empty.json"]["detail"] == "it has no tasks"
    assert "no provider gone" in rows["gone:x"]["detail"]
    states = [source_state(work, i) for i in ("blog", "two", "empty", "fine")]
    assert states == ["open", "open", "open", "completed"]
