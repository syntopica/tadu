"""Stop before reading half of a backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.holds_task_files import holds_task_files
from tadu.todo_layout import LEGACY_TODO_DIR, TODO_CONFIG, TODO_DIR
from tadu.two_backlogs_error import TwoBacklogsError

if TYPE_CHECKING:
    from pathlib import Path


def refuse_two_backlogs(root: Path) -> None:
    """TwoBacklogsError when root holds a backlog in .tadu/ and tasks in todo/.

    A branch made before the move, or an older tadu, can bring them back; reading only one
    folder would hide the tasks of the other.
    """
    folder, legacy = root / TODO_DIR, root / LEGACY_TODO_DIR
    if legacy.is_dir() and (folder / TODO_CONFIG).is_file() and holds_task_files(legacy):
        msg = (
            f"{root}: tasks in both {TODO_DIR}/ and {LEGACY_TODO_DIR}/; "
            "run tadu migrate --write to bring them together"
        )
        raise TwoBacklogsError(msg)
