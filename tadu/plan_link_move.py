"""Find the links of adopted sources a move has to change."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.adopt_backlog import adopt_backlog
from tadu.args_scope import args_scope
from tadu.fetched_workspace import fetched_workspace
from tadu.link_move import LinkMove
from tadu.load_local_config import load_local_config
from tadu.readable_source_links import readable_source_links
from tadu.relinked_source import relinked_source
from tadu.require_git_identity import require_git_identity
from tadu.short_task_id import short_task_id
from tadu.source_mark_pattern import SOURCE_MARK_PATTERN
from tadu.task_command_error import TaskCommandError
from tadu.task_strings import task_strings
from tadu.tool_call import TOOL_CALL
from tadu.unmarked_link_tasks import unmarked_link_tasks
from tadu.workspace_repository import workspace_repository

if TYPE_CHECKING:
    import argparse

    from tadu.move_group import MoveGroup


def plan_link_move(group: MoveGroup, args: argparse.Namespace) -> LinkMove | None:
    """The active links that name a task of the group; None, asking no remote, without a mark.

    `tadu settle` follows a source through the repository and id its link names, so the link
    must follow the task. TaskCommandError without the workspace that has the links, and for a
    tool call, which uses no network. HistoryError when a remote cannot be asked.
    """
    # keys: the ids of the group, each once
    marked = {
        task_id: group.new_ids[task_id]
        for task_id, (opened, _) in group.found.items()
        if any(SOURCE_MARK_PATTERN.fullmatch(link) for link in task_strings(opened.task, "links"))
    }
    if not marked:
        return None
    if args.workspace is None or TOOL_CALL.get():
        named = ", ".join(short_task_id(group.source, task_id) for task_id in marked)
        msg = (
            f"{named} is linked to an adopted source: move it on the command line with "
            "--workspace, and --repository and --to as keys of it, so that the link follows; or "
            "release the source and remove the urn:uuid: link with tadu set"
        )
        raise TaskCommandError(msg)
    directory = Path(args.workspace)
    workspace, tip = fetched_workspace(directory)
    scope = args_scope(args)
    source = workspace_repository(scope, workspace)
    to = workspace_repository(replace(scope, repository=args.to), workspace)
    move = LinkMove(directory, readable_source_links(tip), source, to, marked)
    ends = {(source, old) for old in marked} | {(to, new) for new in marked.values()}
    linked = {(task.repository, task.task) for link in move.links for task in link.tasks} & ends
    lost = [old for old, new in marked.items() if not {(source, old), (to, new)} & linked]
    if lost:
        named = ", ".join(short_task_id(group.source, task_id) for task_id in lost)
        msg = (
            f"{named} is linked to an adopted source, and no link of this workspace names it: "
            "give the --workspace it was adopted in"
        )
        raise TaskCommandError(msg)
    if unmarked := unmarked_link_tasks(group, move):
        named = ", ".join(short_task_id(group.source, task_id) for task_id in unmarked)
        msg = (
            f"{named} lacks the urn:uuid: link its source link expects: bring this backlog up to "
            "date with its remote, or put the link back with tadu set"
        )
        raise TaskCommandError(msg)
    links = tuple(
        link for link in move.links if link.released is None and relinked_source(link, move) != link
    )
    if not links:
        return None
    entry = next(entry for entry in workspace.repositories if entry.key == to)
    adopt_backlog(load_local_config(directory, workspace).paths[to], entry)
    require_git_identity(tip.root)
    return replace(move, links=links)
