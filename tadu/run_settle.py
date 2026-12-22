"""The settle command: complete each source whose tasks are done on their remotes."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, cast

from tadu.active_link import active_link
from tadu.complete_link import complete_link
from tadu.config_error import ConfigError
from tadu.evaluate_links import evaluate_links
from tadu.failed_if_interrupted import failed_if_interrupted
from tadu.history_error import HistoryError
from tadu.invalid_link_sources import invalid_link_sources
from tadu.print_settle import print_settle
from tadu.read_source_links import read_source_links
from tadu.remote_reader import RemoteReader
from tadu.save_settle_status import save_settle_status
from tadu.settle_exit import settle_exit
from tadu.settle_row import SettleRow
from tadu.settle_status import SettleStatus
from tadu.shown_text import shown_text
from tadu.source_scope import source_scope
from tadu.unallowed_row import unallowed_row
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    import argparse
    from datetime import date

    from tadu.linked_task import LinkedTask
    from tadu.source_link import SourceLink

# whatever stops the run; ValueError covers the provider's and the link's errors
_FAILURES = (ConfigError, HistoryError, WorkspaceError, OSError, RuntimeError, ValueError)


def run_settle(args: argparse.Namespace, _today: date) -> int:
    """Exit status of `tadu settle`; it writes no repository; `--write` keeps its result."""
    entries: list[tuple[str, tuple[LinkedTask, ...], SettleRow]] = []
    invalid: set[tuple[str, str]] = set()
    failed = False
    with failed_if_interrupted(args):
        try:
            workspace, tip, local, providers = source_scope(args)
            links, broken = read_source_links(tip)
            invalid.update(broken)
            first = invalid_link_sources(tip)
            entries += evaluate_links(links, providers, RemoteReader(workspace, local), first)
            for index, (source, tasks, row) in enumerate(entries):
                if row.code == "due":
                    # a due row has one link
                    link = cast("SourceLink", active_link(links, source))
                    found = unallowed_row(args, link, providers)
                    # keys: an index of the list itself
                    entries[index] = (
                        source,
                        tasks,
                        found or complete_link(args, link, invalid, first),
                    )
        except _FAILURES as error:
            print(f"tadu settle: {shown_text(str(error), 1000)}", file=sys.stderr)
            failed = True
        for name, reason in sorted(invalid):
            entries.append(
                (f"source-links/{name}", (), SettleRow("invalid", person=True, detail=reason))
            )
        rows = [row for _, _, row in entries]
        status = settle_exit(rows, failed=failed)
        if args.write:
            result, person = "failed" if failed else "ran", sum(row.person for row in rows)
            last = SettleStatus(datetime.now(UTC), result, len(rows), person)
            save_settle_status(Path(args.workspace), last)
    print_settle(entries, as_json=args.json)
    return status
