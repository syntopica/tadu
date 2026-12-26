"""The move command."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.backlog_locks import backlog_locks
from tadu.find_move_group import find_move_group
from tadu.history_error import HistoryError
from tadu.move_backlogs import move_backlogs
from tadu.move_target import move_target
from tadu.plan_link_move import plan_link_move
from tadu.plan_moves import plan_moves
from tadu.print_moves import print_moves
from tadu.save_moves import save_moves
from tadu.source_link_error import SourceLinkError
from tadu.task_command_error import TaskCommandError
from tadu.task_file_error import TaskFileError
from tadu.unreadable_file_error import UnreadableFileError
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    import argparse
    from datetime import date

_REFUSALS = (
    HistoryError,
    SourceLinkError,
    TaskCommandError,
    TaskFileError,
    UnreadableFileError,
    WorkspaceError,
)


def run_task_move(args: argparse.Namespace, today: date) -> int:
    """Move open tasks to the backlog of another repository, and close them here as moved.

    A move that stopped halfway is finished by running it again. Exit 2 when it is refused,
    and then neither backlog changed, or when a link could not be published, which says so.
    """
    try:
        to = move_target(args)
        source, target = move_backlogs(args.path, to)
        with backlog_locks(Path(args.path), Path(to)):
            group = find_move_group(source, target, args.ids)
            moves = plan_moves(group, args, today.isoformat())
            saved = save_moves(group, moves, plan_link_move(group, args), write=args.write)
    except _REFUSALS as error:
        print(f"tadu move: {error}", file=sys.stderr)
        return 2
    print_moves(group, list(zip(moves, saved, strict=True)), today, write=args.write)
    return 0
