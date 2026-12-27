"""Publish the links of adopted sources whose tasks are written in another repository."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.current_source_link import current_source_link
from tadu.history_error import HistoryError
from tadu.publish_link import publish_link
from tadu.relinked_source import relinked_source
from tadu.source_link_error import SourceLinkError
from tadu.task_command_error import TaskCommandError
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    from tadu.link_move import LinkMove

# neither the source nor a repository is named: the message stays in the workspace's history
_MESSAGE = "chore: move the task of a source"


def publish_link_move(move: LinkMove) -> None:
    """One commit per link; TaskCommandError, with how to go on, when one is not published.

    The tasks are still open where they were, so the same command does what is left.
    """
    try:
        for link in move.links:
            publish_link(
                move.workspace,
                # the link as the remote has it now: it may have changed since it was planned
                lambda links, planned=link: relinked_source(  # type: ignore[misc]
                    current_source_link(links, planned, move), move
                ),
                _MESSAGE,
            )
    except (HistoryError, SourceLinkError, WorkspaceError) as error:
        msg = (
            f"{error}\ntadu move: the tasks are written there and still open here: run the same "
            "command again to finish"
        )
        if isinstance(error, HistoryError):
            msg += (
                "; if the push was refused, check that you may push to that branch of the "
                "workspace's remote, and its protection rules"
            )
        raise TaskCommandError(msg) from error
