"""Read everything again and complete one source, if it is still due."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.complete_due import complete_due
from tadu.evaluate_links import evaluate_links
from tadu.held_since_read import held_since_read
from tadu.remote_reader import RemoteReader
from tadu.settle_row import SettleRow
from tadu.source_scope import source_scope

if TYPE_CHECKING:
    import argparse

    from tadu.source_link import SourceLink


def complete_link(
    args: argparse.Namespace,
    link: SourceLink,
    invalid: set[tuple[str, str]],
    first: dict[str, str | None],
) -> SettleRow:
    """`link` as the first read had it; new invalid files are added to `invalid`.

    What source_scope and read_source_links raise comes through: without the workspace's
    remote nothing may be completed.
    """
    workspace, tip, local, providers = source_scope(args)
    held = held_since_read(tip, link, invalid, first)
    if held is not None:
        return SettleRow("held", person=True, detail=held)
    reader = RemoteReader(workspace, local)
    ((_, _, row),) = evaluate_links((link,), providers, reader, {})
    if row.code != "due":
        return row
    # asking took a while: only the completion itself may leave room for a release or a new link
    _, tip, _, providers = source_scope(args)
    held = held_since_read(tip, link, invalid, first)
    if held is not None:
        return SettleRow("held", person=True, detail=held)
    return complete_due(Path(args.workspace), link, providers)
