"""Say why the run may not complete a due link at all."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.may_complete import may_complete
from tadu.settle_row import SettleRow
from tadu.split_source import split_source

if TYPE_CHECKING:
    import argparse

    from tadu.provider import Provider
    from tadu.source_link import SourceLink


def unallowed_row(
    args: argparse.Namespace, link: SourceLink, providers: dict[str, Provider]
) -> SettleRow | None:
    """None when it may: then nothing has to be read again to say the source stays due."""
    # first what --write would not change
    if not may_complete(providers[split_source(link.source)[0]], Path(args.workspace)):
        said = "this workspace is not in `auto` for its provider"
    elif not args.write:
        said = "every task is done: add --write to complete it"
    else:
        return None
    return SettleRow("due", person=True, detail=said)
