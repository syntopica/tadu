"""The migrate command: a tadu v1 Markdown backlog becomes a task backlog (format v2)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.counted import counted
from tadu.legacy_report import legacy_report
from tadu.migration_refusal import migration_refusal
from tadu.migration_tasks import migration_tasks
from tadu.task_problems import task_problems
from tadu.task_states import OPEN_TASK_STATES
from tadu.unplaced_report import unplaced_report
from tadu.v1_texts import v1_texts
from tadu.write_migration import write_migration

if TYPE_CHECKING:
    import argparse


def run_migrate(args: argparse.Namespace) -> int:
    """Print the plan; with --write, write .tadu/ and remove the converted files (git keeps them).

    The files are written into a staging folder, flushed to disk once and renamed to .tadu/, so
    thousands of tasks convert in seconds and an interrupted run leaves no half-written .tadu/.

    Tasks doctor would flag (a closed item without evidence, say) are still written and listed,
    so nothing is lost; fix them after migrating. Exit 2 when there is nothing to migrate, or
    when a file was edited meanwhile: that file is kept.
    """
    root = Path(args.path)
    reason = migration_refusal(root)
    if reason is not None:
        print(f"tadu migrate: {root}: {reason}", file=sys.stderr)
        return 2
    texts = v1_texts(root)  # before the tasks are made: what is removed must still be this
    tasks, categories = migration_tasks(root)
    opened = sum(1 for task in tasks if task["state"] in OPEN_TASK_STATES)
    closed = counted(len(tasks) - opened, "closed task")
    named = counted(len(categories), "category", "categories")
    verb = "wrote" if args.write else "would write"
    print(f"tadu migrate: {verb} {opened} open and {closed}, {named}")
    print(unplaced_report(root), end="")
    print(legacy_report(root), end="")
    for task in tasks:
        problems = task_problems({k: v for k, v in task.items() if v not in (None, "", [])})
        if problems:
            print(f"  {task['id']} {task['title']!r}: {'; '.join(problems)}")
    converted = ", ".join(texts)
    if not args.write:
        print(f"tadu migrate: then remove {converted} (dry run: add --write)")
        return 0
    if not write_migration(root, texts, tasks, categories):
        return 2
    print(f"tadu migrate: removed {converted}; run tadu sync --write to update the agent rules")
    return 0
