"""Publish the link of an adopted task; a task left without one is said, with how to finish."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.adopted_link import adopted_link
from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.publish_link import publish_link
from tadu.readable_source_links import readable_source_links
from tadu.source_link_error import SourceLinkError
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    import argparse

    from tadu.linked_task import LinkedTask
    from tadu.source_link import SourceLink

# the source is not named: the message stays in the workspace's history
_MESSAGE = "chore: link a source to a task"


def publish_adoption(args: argparse.Namespace, task: LinkedTask, path: str, revision: str) -> bool:
    """False, said on stderr, when the link of the task written at `path` may not be published."""
    directory = Path(args.workspace)

    def edit(links: tuple[SourceLink, ...]) -> SourceLink:
        # publish_link hands over the valid links only, and an invalid one may be this source's
        readable_source_links(fetch_remote_tip(directory))
        return adopted_link(links, args.source, revision, task)

    try:
        publish_link(directory, edit, _MESSAGE)
    except (HistoryError, SourceLinkError, WorkspaceError) as error:
        print(
            f"tadu adopt: {error}\n"
            f"tadu adopt: {path} is written in {task.repository} without a confirmed link: run "
            f"the command again with --task {task.task} instead of --title and the task options",
            file=sys.stderr,
        )
        if isinstance(error, HistoryError):
            print(
                "tadu adopt: if the push was refused, check that you may push to that branch "
                "of the workspace's remote, and its protection rules",
                file=sys.stderr,
            )
        return False
    return True
