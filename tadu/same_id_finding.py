"""The finding for a task file whose id an earlier file already has."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.two_copies_advice import two_copies_advice

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def same_id_finding(file: TaskFile, earlier: TaskFile, todo: Path) -> Finding:
    """J007 on the later file; an open copy with a closed one is a close or a reopen that stopped.

    Both write the new file first and delete the old one second; run again, they finish.
    """
    message = f"id also used by {earlier.path}"
    advice = two_copies_advice(earlier, file, todo)
    if advice:
        message += f"; {advice}"
    return Finding("J007", "error", str(file.path), 0, message)
