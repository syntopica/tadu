"""Find task files where no command reads them."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.relative_posix import relative_posix
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TASK_SUFFIX

if TYPE_CHECKING:
    from pathlib import Path


def stray_task_findings(todo: Path) -> tuple[Finding, ...]:
    """A J006 error per t-*.json file outside open/, closed/ and archive/, in path order."""
    pattern = f"t-*{TASK_SUFFIX}"
    # path-name: .tadu, or todo before the move; shown to a person
    name = todo.name
    stray = [*todo.glob(pattern)]
    for folder in todo.iterdir():
        # path-name: a folder right below the todo folder
        if folder.is_dir() and folder.name not in (OPEN_DIR, CLOSED_DIR, ARCHIVE_DIR):
            stray += folder.rglob(pattern)
    return tuple(
        Finding(
            "J006",
            "error",
            str(path),
            0,
            f"a task file in {relative_posix(path.parent, todo.parent) or name}/, where no "
            f"command reads it; an open task belongs in {name}/{OPEN_DIR}/, a closed one in "
            f"{name}/{CLOSED_DIR}/",
        )
        for path in sorted(stray)
    )
