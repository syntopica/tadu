"""Say what each source that is still followed needs."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.active_link import active_link
from tadu.decide_link import decide_link
from tadu.invalid_may_hold import invalid_may_hold
from tadu.settle_row import SettleRow
from tadu.source_items import source_items
from tadu.source_link_error import SourceLinkError

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask
    from tadu.provider import Provider
    from tadu.remote_reader import RemoteReader
    from tadu.source_link import SourceLink

_REPAIR = "keep one, remove the others from source-links/, push"


def evaluate_links(
    links: tuple[SourceLink, ...],
    providers: dict[str, Provider],
    reader: RemoteReader,
    doubts: dict[str, str | None],
) -> list[tuple[str, tuple[LinkedTask, ...], SettleRow]]:
    """Source, tasks and row, one for each source with an unreleased link, in the links' order."""
    followed: dict[str, list[SourceLink]] = {}
    for link in links:
        if link.released is None:
            followed.setdefault(link.source, []).append(link)
    items = source_items(tuple(s for s, held in followed.items() if len(held) == 1), providers)
    found: list[tuple[str, tuple[LinkedTask, ...], SettleRow]] = []
    for source, held in followed.items():
        tasks = tuple(task for link in held for task in link.tasks)
        try:
            active_link(links, source)
        except SourceLinkError as error:
            found.append(
                (source, tasks, SettleRow("invalid", person=True, detail=f"{error}; {_REPAIR}"))
            )
            continue
        row = decide_link(held[0], items[source], tuple(map(reader.task, tasks)))
        if row.code == "due" and invalid_may_hold(source, doubts, doubts):
            said = "an invalid file in source-links/ names this source: fix or remove it"
            row = SettleRow("held", person=True, detail=said)
        found.append((source, tasks, row))
    return found
