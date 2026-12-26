"""Say what doctor will report about a task a command writes."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.new_task_findings import new_task_findings

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.task_file import TaskFile


def print_new_task_findings(
    command: str,
    todo: Path,
    change: tuple[TaskFile | None, dict[str, object], *tuple[dict[str, object], ...]],
    today: date,
) -> None:
    """One stderr line per finding the change causes; `change` is as new_task_findings takes it.

    A dry run says it too, before anything is written. The exit status stays the command's own.
    """
    for one in new_task_findings(todo, change, today):
        print(
            f"tadu {command}: note: tadu doctor will report {one.code}: {one.message}",
            file=sys.stderr,
        )
