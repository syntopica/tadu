"""A workspace where `mail:a` became one done task of `shop`."""

from pathlib import Path

from push_link import push_link
from settle_task import settle_task
from source_checkouts import SourceWorkspace
from source_workspace import source_workspace


def settle_workspace(tmp_path: Path, *, auto: bool = True, **item: object) -> SourceWorkspace:
    """Everything pushed; `item` changes what the provider says about `a`."""
    source: dict[str, object] = {"state": "open", "revision": "r1"} | item
    work = source_workspace(tmp_path, {"a": source}, auto=auto)
    task, linked = settle_task(1)
    work.push_task("shop", task)
    push_link(work, "a", "mail:a", linked)
    return work
