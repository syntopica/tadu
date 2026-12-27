"""The fmt command."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.backlog_unchanged import backlog_unchanged
from tadu.canonical_task_text import canonical_task_text
from tadu.checkout_top import checkout_top
from tadu.counted import counted
from tadu.fact_write_error import FactWriteError
from tadu.find_fact_manifests import find_fact_manifests
from tadu.fmt_fact_files import fmt_fact_files
from tadu.load_task_files import load_task_files
from tadu.task_backlog_dir import task_backlog_dir
from tadu.task_command_error import TaskCommandError
from tadu.write_file_atomically import write_file_atomically

if TYPE_CHECKING:
    import argparse


def run_fmt(args: argparse.Namespace) -> int:
    """Rewrite task and fact files that are not in canonical form; values never change, only the layout.

    Files from a newer format version and files that are not JSON are left alone, and so is a
    fact file whose rewrite would change its content, and so its seal.
    """
    root = Path(args.path)
    top = checkout_top(root) if root.is_dir() else None
    try:
        todo = task_backlog_dir(args.path)
    except TaskCommandError as error:
        if top is None or not find_fact_manifests(top):
            print(f"tadu fmt: {error}", file=sys.stderr)
            return 2
        todo = None
    files = load_task_files(todo)[0] if todo is not None else []
    changed = [
        f
        for f in files
        if f.writable and f.text.replace("\r\n", "\n") != canonical_task_text(f.task)
    ]
    for file in changed:
        print(file.path.relative_to(root).as_posix())
        if args.write:
            if not backlog_unchanged((file.path, file.text)):
                return 2
            write_file_atomically(file.path, canonical_task_text(file.task))
    try:
        facts = fmt_fact_files(top, write=args.write, held=root) if top is not None else ()
    except FactWriteError as error:
        print(f"tadu fmt: {error}", file=sys.stderr)
        return 2
    for path in facts:
        print(Path(os.path.relpath(path, root.resolve())).as_posix())
    count = len(changed) + len(facts)
    verb = "rewrote" if args.write else "would rewrite"
    print(
        f"tadu fmt: {verb} {counted(count, 'file')}"
        + ("" if args.write or not count else " (dry run: add --write)")
    )
    return 0
