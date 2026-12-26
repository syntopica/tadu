"""The move command."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.backlog_locks import backlog_locks
from tadu.move_backlogs import move_backlogs
from tadu.plan_move import plan_move
from tadu.print_new_task_findings import print_new_task_findings
from tadu.save_move import save_move
from tadu.short_task_id import short_task_id
from tadu.task_command_error import TaskCommandError
from tadu.task_file_error import TaskFileError
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    import argparse
    from datetime import date


def run_task_move(args: argparse.Namespace, today: date) -> int:
    """Move an open task to the backlog of another repository, and close it here as moved.

    A move that stopped halfway is finished by running it again. Exit 2 when it is refused;
    then neither backlog changed.
    """
    try:
        source, target = move_backlogs(args.root, args.to)
        with backlog_locks(Path(args.root), Path(args.to)):
            move = plan_move(source, target, args, today.isoformat())
            name = short_task_id(source, str(move.opened.task["id"]))
            moved, closed = save_move(source, target, move, write=args.write)
    except (TaskCommandError, TaskFileError, UnreadableFileError) as error:
        print(f"tadu move: {error}", file=sys.stderr)
        return 2
    verb = "moved" if args.write else "would move"
    if move.copy:
        verb = f"{'finished' if args.write else 'would finish'} the stopped move of"
    print(f"tadu move: {verb} {name} -> {moved}\n  closed here: {closed}")
    if not args.write:
        print("(dry run: add --write)")
    if move.copy is None:
        print_new_task_findings("move", target, (None, move.task), today)
    print_new_task_findings("move", source, (move.opened, move.record), today)
    return 0
