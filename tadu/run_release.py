"""The release command: a link stops counting and its source is left as it is."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.fetched_workspace import fetched_workspace
from tadu.history_error import HistoryError
from tadu.provider_error import ProviderError
from tadu.publish_link import publish_link
from tadu.readable_source_links import readable_source_links
from tadu.released_link import released_link
from tadu.shown_text import shown_text
from tadu.source_link_error import SourceLinkError
from tadu.split_source import split_source
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    import argparse
    from datetime import date

    from tadu.source_link import SourceLink

# the source is not named: the message stays in the workspace's history
_MESSAGE = "chore: release a source"


def run_release(args: argparse.Namespace, today: date) -> int:
    """Exit status of `tadu release`, 0 or 2; no provider is loaded or asked."""
    directory = Path(args.workspace)

    def edit(_links: tuple[SourceLink, ...]) -> SourceLink:
        # publish_link hands over the valid links only, and an invalid one may be this source's
        links = readable_source_links(fetch_remote_tip(directory))
        return released_link(links, args.source, today)

    publishing = False
    try:
        split_source(args.source)
        tip = fetched_workspace(directory)[1]
        link = released_link(readable_source_links(tip), args.source, today)
        if args.write:
            publishing = True
            link = publish_link(directory, edit, _MESSAGE)
    except (HistoryError, ProviderError, SourceLinkError, WorkspaceError) as error:
        print(f"tadu release: {error}", file=sys.stderr)
        if publishing and isinstance(error, HistoryError):
            print(
                "tadu release: run it again without --write first: the dry run lists the tasks "
                "the link holds now\n"
                "tadu release: no active link means the release was published; tasks you do not "
                "expect mean the source was adopted again\n"
                "tadu release: if the push was refused, check that you may push to that branch "
                "of the workspace's remote, and its protection rules",
                file=sys.stderr,
            )
        return 2
    keys = [f"{task.repository} {task.task}" for task in link.tasks]
    if args.json:
        # exact, so a program can pass them back; json.dumps escapes what a terminal would act on
        value = {"source": args.source, "released": link.released, "tasks": keys}
        print(json.dumps(value | {"written": args.write}))
        return 0
    print(f"{shown_text(args.source, 1100)}: released {link.released}")
    for key in keys:
        print(f"  - {shown_text(key)}")
    if not args.write:
        print("tadu release: dry run: add --write to publish the release")
    return 0
