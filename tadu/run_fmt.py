"""The fmt command."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.checkout_top import checkout_top
from tadu.counted import counted
from tadu.fact_write_error import FactWriteError
from tadu.find_fact_manifests import find_fact_manifests
from tadu.fmt_fact_files import fmt_fact_files
from tadu.fmt_task_files import fmt_task_files
from tadu.is_task_backlog import is_task_backlog
from tadu.task_backlog_dir import task_backlog_dir
from tadu.task_command_error import TaskCommandError
from tadu.with_backlog_lock import with_backlog_lock

if TYPE_CHECKING:
    import argparse


def run_fmt(args: argparse.Namespace) -> int:
    """Rewrite task and fact files that are not in canonical form; values never change, only the layout.

    Files from a newer format version and files that are not JSON are left alone, and so is a
    fact file whose rewrite would change its content, and so its seal. The backlog's lock goes
    before the first collection's is taken: two of these commands could wait for each other.
    """
    root = Path(args.path)
    top = checkout_top(root) if root.is_dir() else None

    def fmt_tasks() -> int:
        if top is not None and not is_task_backlog(root) and find_fact_manifests(top):
            return 0
        done = fmt_task_files(task_backlog_dir(args.path), write=args.write)
        for path in done:
            print(path.relative_to(root).as_posix())
        return len(done)

    try:
        count = with_backlog_lock(args.path, fmt_tasks)
        facts = fmt_fact_files(top, write=args.write) if top is not None else ()
    except (FactWriteError, TaskCommandError) as error:
        print(f"tadu fmt: {error}", file=sys.stderr)
        return 2
    for path in facts:
        print(Path(os.path.relpath(path, root.resolve())).as_posix())
    count += len(facts)
    verb = "rewrote" if args.write else "would rewrite"
    print(
        f"tadu fmt: {verb} {counted(count, 'file')}"
        + ("" if args.write or not count else " (dry run: add --write)")
    )
    return 0
