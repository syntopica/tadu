"""What another clone pushes between the evaluation of a source and its completion."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from git_repo import commit, git
from meanwhile_workspace import NAMES
from push_link import push_link
from settle_task import settle_task
from source_workspace import WORKSPACE

from tadu.source_link import SourceLink
from tadu.source_link_text import source_link_text

if TYPE_CHECKING:
    from collections.abc import Callable

    from source_checkouts import SourceWorkspace

    from tadu.linked_task import LinkedTask


def meanwhile_gaps(
    work: SourceWorkspace, links: dict[str, LinkedTask], extra: LinkedTask
) -> dict[str, Callable[[], None]]:
    """By the name of the source about to be completed."""

    def push(files: dict[str, str]) -> None:
        commit(work.root, files, "Meanwhile")
        git(work.root, "push", "-q", "origin", "main")

    def released(source: str) -> str:
        link = SourceLink(f"{source}.json", f"mail:{source}", "r1", (links[source],), "2026-11-02")
        return source_link_text(link)

    def again() -> None:
        push({"source-links/again.json": released("again")})
        push_link(work, "again-2", "mail:again", links["again"])

    def reopened() -> None:
        task = settle_task(NAMES.index("reopened") + 1, state="pending")[0]
        shop, file = work.repositories["shop"], f"{links['reopened'].task}.json"
        commit(shop, {f".tadu/closed/{file}": "", f".tadu/open/{file}": json.dumps(task)}, "Again")
        git(shop, "push", "-q", "origin", "main")

    return {
        "added": lambda: push_link(work, "added", "mail:added", links["added"], extra),
        "released": lambda: push({"source-links/released.json": released("released")}),
        "deleted": lambda: push({"source-links/deleted.json": ""}),
        "again": again,
        "second": lambda: push_link(work, "second-2", "mail:second", extra),
        "reopened": reopened,
        "branch": lambda: push({"tadu-workspace.toml": f'{WORKSPACE}branch = "next"\n'}),
        # a file that names another source stops nothing
        "other": lambda: push({"source-links/x.json": '{"source": "mail:elsewhere"}'}),
        "named": lambda: push({"source-links/y.json": '{"source": "mail:named"}'}),
        "unread": lambda: push({"source-links/z.json": "{"}),
    }
