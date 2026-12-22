"""Sources due one after another, one for each thing another clone may push meanwhile."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from git_repo import commit, git
from push_link import push_link
from settle_task import settle_task
from source_workspace import source_workspace

if TYPE_CHECKING:
    from pathlib import Path

    from source_checkouts import SourceWorkspace

    from tadu.linked_task import LinkedTask

NAMES = (
    "added",
    "released",
    "deleted",
    "again",
    "second",
    "reopened",
    "branch",
    "other",
    "named",
    "unread",
)


def meanwhile_workspace(
    tmp_path: Path,
) -> tuple[SourceWorkspace, dict[str, LinkedTask], LinkedTask]:
    """With the links by name and one more task, still open, to add to a link.

    blog's `next` branch has the task of `branch` open again.
    """
    items: dict[str, dict[str, object]] = {
        name: {"state": "open", "revision": "r1"} for name in NAMES
    }
    work = source_workspace(tmp_path, items)
    links: dict[str, LinkedTask] = {}
    for number, name in enumerate(NAMES, 1):
        key = "blog" if name == "branch" else "shop"
        task, links[name] = settle_task(number, key)
        work.push_task(key, task)
        push_link(work, name, f"mail:{name}", links[name])
    extra_task, extra = settle_task(99, state="pending")
    work.push_task("shop", extra_task)
    blog = work.repositories["blog"]
    git(blog, "switch", "-q", "-c", "next")
    opened = settle_task(NAMES.index("branch") + 1, "blog", "pending")[0]
    file = f"{links['branch'].task}.json"
    commit(blog, {f"todo/closed/{file}": "", f"todo/open/{file}": json.dumps(opened)}, "Next")
    git(blog, "push", "-q", "origin", "next")
    return work, links, extra
