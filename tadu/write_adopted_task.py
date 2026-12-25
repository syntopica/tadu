"""Write the task of an adoption under its backlog's lock."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.adopted_task import adopted_task
from tadu.print_new_task_findings import print_new_task_findings
from tadu.save_task import save_task
from tadu.todo_folder import todo_folder
from tadu.with_backlog_lock import with_backlog_lock

if TYPE_CHECKING:
    import argparse
    from datetime import date
    from pathlib import Path

    from tadu.source_link import SourceLink


def write_adopted_task(
    args: argparse.Namespace, today: date, root: Path, link: SourceLink | None
) -> tuple[str, str, str]:
    """The id, mark and path of the task written in the backlog at `root`."""
    written: list[tuple[str, str, str]] = []

    def run() -> int:
        # read again: the task may have changed while the network was asked
        task, old, mark = adopted_task(args, today, todo_folder(root), link)
        written.append((str(task["id"]), mark, save_task(todo_folder(root), task, old, write=True)))
        print_new_task_findings("adopt", todo_folder(root), (old, task), today)
        return 0

    with_backlog_lock(str(root), run)
    return written[0]
