"""The set command."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.is_task_backlog import is_task_backlog
from tadu.run_task_change import run_task_change

if TYPE_CHECKING:
    import argparse
    from datetime import date

MARKDOWN_ITEMS = "a TODO.md backlog has no task files; tadu mark changes its items"


def run_set(args: argparse.Namespace, today: date) -> int:
    """Change fields of one task, validated before writing; exit 2 when refused."""
    if (Path(args.path) / "TODO.md").is_file() and not is_task_backlog(Path(args.path)):
        print(f"tadu set: {args.path}: {MARKDOWN_ITEMS}", file=sys.stderr)
        return 2
    return run_task_change("set", args, args.changes, today)
