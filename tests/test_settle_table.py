import json
from pathlib import Path

import pytest
from git_repo import commit, git
from provider_requests import provider_requests
from push_link import push_link
from push_links import push_links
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
    commit(shop, {f".tadu/open/{name}": "", f".tadu/closed/{name}": closed}, "Close")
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
    (task_a, a), (task_b, b) = settle_task(1), settle_task(2)
    work.push_task("shop", task_a, task_b)
    push_links(work, {"a": ("mail:a", a), "b": ("mail:b", b)})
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
    task_blog, blog = settle_task(1, "blog")
    (task_two, two), (task_fine, fine) = settle_task(2), settle_task(3)
    work.push_task("blog", task_blog)
    work.push_task("shop", task_two, task_fine)
    empty = '{"version": 1, "source": "mail:empty", "revision": "r1", "tasks": []}'
    commit(work.root, {"source-links/empty.json": empty}, "Empty")
    push_links(
        work,
        {
            "blog": ("mail:blog", blog),
            "two": ("mail:two", two),
            # two active links, and a provider that is not configured
            "two-again": ("mail:two", two),
            "gone": ("gone:x", two),
            "fine": ("mail:fine", fine),
        },
    )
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
    assert "merge their `tasks`" in rows["mail:two"]["detail"]
    assert rows["source-links/empty.json"]["detail"] == "it has no tasks"
    assert "no provider gone" in rows["gone:x"]["detail"]
    states = [source_state(work, i) for i in ("blog", "two", "empty", "fine")]
    assert states == ["open", "open", "open", "completed"]
