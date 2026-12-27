"""Tell the paths that hold a backlog from those an instruction file may have."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_file_names import BACKLOG_FILE_NAMES
from tadu.todo_folder import todo_folder
from tadu.todo_layout import TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path


def is_backlog_target(target: Path, root: Path) -> bool:
    """True for a resolved path that is a backlog file of `root`, or lies in its task folder.

    Also before the file exists, and in any case: `todo.md` is TODO.md on many disks.
    """
    parts = [part.casefold() for part in target.relative_to(root.resolve()).parts]
    # path-name: .tadu, or todo while the backlog is still there
    if parts[0] in (TODO_DIR, todo_folder(root).name):
        return True
    return len(parts) == 1 and parts[0] in {name.casefold() for name in BACKLOG_FILE_NAMES}
