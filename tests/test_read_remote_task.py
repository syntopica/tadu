import json
from pathlib import Path

import pytest
from git_repo import commit, git, git_repo
from remote_repo import remote_repo

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.linked_task import LinkedTask
from tadu.read_remote_task import read_remote_task
from tadu.remote_task_files import remote_task_files
from tadu.remote_tip import RemoteTip

MARK = "urn:uuid:11111111-1111-4111-8111-111111111111"
CONFIG = json.dumps({"tadu": 2, "categories": {"shop": "Shop"}})
TODO = "apps/api/.tadu"
DONE: dict[str, object] = {"state": "done", "closed": "2025-03-04", "result": "Sent"}
DONE |= {"evidence": ["mail"]}
CANCELLED: dict[str, object] = {"state": "cancelled", "closed": "2025-03-04", "resolution": "No"}
UNMARKED: dict[str, object] = {"links": ["https://example.com/quote"]}
# name: (folders holding a file, changes to the task, expected state, text in the reason)
CASES: dict[str, tuple[tuple[str, ...], dict[str, object] | str, str, str]] = {
    "none": ((), {}, "absent", ""),
    "open": (("open",), {}, "open", ""),
    "unmarked": (("open",), UNMARKED, "unreadable", "mark"),
    "done": (("closed",), DONE, "done", ""),
    "archived": (("archive/2025/03",), DONE, "done", ""),
    "archived by year": (("archive/2025",), DONE, "done", ""),
    "cancelled": (("closed",), CANCELLED, "cancelled", ""),
    "done unmarked": (("closed",), DONE | UNMARKED, "unreadable", "mark"),
    "cancelled unmarked": (("closed",), CANCELLED | UNMARKED, "unreadable", "mark"),
    "done in open": (("open",), DONE, "unreadable", "open/"),
    "two": (("open", "closed"), DONE, "unreadable", "2 files"),
    "backup": (("backup",), DONE, "unreadable", "backup"),
    "nested": (("closed/old",), DONE, "unreadable", "closed/old"),
    "wrong month": (("archive/2025/04",), DONE, "unreadable", "2025/04"),
    "other id": (
        ("closed",),
        DONE | {"id": "t-99999999-0000-4000-8000-000000000000"},
        "unreadable",
        "file name",
    ),
    "broken": (("closed",), "{", "unreadable", "not JSON"),
    "bytes": (("closed",), "\udcff", "unreadable", "UTF-8"),
    "newer": (("closed",), DONE | {"tadu": 3}, "unreadable", "newer"),
    "invalid": (("closed",), DONE | {"priority": "top"}, "unreadable", "priority"),
}


def task_id(name: str) -> str:
    return f"t-{list(CASES).index(name):08}-0000-4000-8000-000000000000"


def text(name: str, changes: dict[str, object] | str) -> str:
    if isinstance(changes, str):
        return changes
    task: dict[str, object] = {"tadu": 2, "id": task_id(name), "title": name, "state": "pending"}
    task |= {"category": "shop", "type": "bug", "priority": "normal", "links": [MARK]}
    return json.dumps(task | changes)


@pytest.fixture(scope="module")
def pushed(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[RemoteTip, dict[str, tuple[str, ...]]]:
    root = git_repo(tmp_path_factory.mktemp("tasks"))
    for name, (folders, changes, _, _) in CASES.items():
        for folder in folders:
            path = root / TODO / folder / f"{task_id(name)}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text(name, changes).encode(errors="surrogateescape"))
    sha = commit(root, {f"{TODO}/tadu.json": CONFIG}, "Tasks")
    tip = RemoteTip(root, "main", sha, "")
    return tip, remote_task_files(tip, "apps/api")


@pytest.mark.parametrize("name", CASES)
def test_the_pushed_state(pushed: tuple[RemoteTip, dict[str, tuple[str, ...]]], name: str) -> None:
    _, _, state, reason = CASES[name]
    found = read_remote_task(*pushed, LinkedTask("shop", task_id(name), MARK))
    assert found.state == state
    assert reason in (found.reason or "")
    assert (found.reason is not None) == (state == "unreadable")


def test_neither_a_local_close_nor_a_replacement_counts(tmp_path: Path) -> None:
    _, clone = remote_repo(tmp_path)
    name = f"{task_id('open')}.json"
    opened = {".tadu/tadu.json": CONFIG, f".tadu/open/{name}": text("open", {})}
    sha = commit(clone, opened, "Open")
    git(clone, "push", "-q", "origin", "main")
    closed = {f".tadu/open/{name}": "", f".tadu/closed/{name}": text("open", DONE)}
    git(clone, "replace", sha, commit(clone, closed, "Close"))
    tip = fetch_remote_tip(clone)
    linked = LinkedTask("shop", task_id("open"), MARK)
    assert tip.commit == sha
    assert read_remote_task(tip, remote_task_files(tip, "."), linked).state == "open"
