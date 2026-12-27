"""The reopen command."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.check_closing_texts import check_closing_texts
from tadu.held_strings import held_strings
from tadu.is_task_backlog import is_task_backlog
from tadu.print_new_task_findings import print_new_task_findings
from tadu.reopen_report import reopen_report
from tadu.reopen_source import reopen_source
from tadu.reopened_task import reopened_task
from tadu.save_task import save_task
from tadu.short_task_id import short_task_id
from tadu.task_backlog_dir import task_backlog_dir
from tadu.task_command_error import TaskCommandError

if TYPE_CHECKING:
    import argparse
    from datetime import date

LOG_IS_APPEND_ONLY = (
    "a TODO.md backlog cannot reopen an item, as its log only grows; "
    "add a new item that names the closed one"
)
BLANK_REASON = "--reason must not be blank"


def run_reopen(args: argparse.Namespace, today: date) -> int:
    """Move a closed task back to open/ as pending, its proof kept in its notes.

    Related tasks are only reported, never changed. A reopen that stopped before deleting the
    closed file is finished by running it again. Exit 2 when the request is refused.
    """
    markdown = (Path(args.path) / "TODO.md").is_file() and not is_task_backlog(Path(args.path))
    reason = args.reason.strip()
    if markdown or not reason:
        print(f"tadu reopen: {LOG_IS_APPEND_ONLY if markdown else BLANK_REASON}", file=sys.stderr)
        return 2
    try:
        todo = task_backlog_dir(args.path)
        closed, opened = reopen_source(todo, args.id, reason)
        for key in ("notes", "evidence"):
            held_strings(closed.task, key)  # refuses a value the notes could not keep whole
        check_closing_texts(closed.task)
        task = opened.task if opened else reopened_task(closed.task, reason, today.isoformat())
        name = short_task_id(todo, str(task["id"]))
        where = save_task(todo, task, closed, write=args.write, copy=opened)
        report = reopen_report(todo, task)
    except TaskCommandError as error:
        print(f"tadu reopen: {error}", file=sys.stderr)
        return 2
    verb = "reopened" if args.write else "would reopen"
    if opened:
        verb = f"{'finished' if args.write else 'would finish'} the stopped reopen of"
    print("\n".join((f"tadu reopen: {verb} {name} as pending -> {where}", *report)))
    if not args.write:
        print("(dry run: add --write)")
    print_new_task_findings("reopen", todo, (closed, task), today)
    return 0
