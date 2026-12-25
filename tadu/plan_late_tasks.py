"""Plan how tasks that came back to todo/ join the backlog in .tadu/."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_move import BacklogMove
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TASK_SUFFIX

if TYPE_CHECKING:
    from pathlib import Path


def plan_late_tasks(legacy: Path, todo: Path) -> BacklogMove:
    """Each task file of `legacy` to the same place in `todo`; one already there is dropped.

    A task `todo` holds with another content or in another state is a conflict: which one is
    right cannot be told.
    """
    if not legacy.is_dir():
        return BacklogMove()
    folders = (OPEN_DIR, CLOSED_DIR, ARCHIVE_DIR)
    pattern = f"t-*{TASK_SUFFIX}"
    # path-name: a task file is named after its id, whatever folder it is in
    # keys: a task in two folders is reported by doctor; either one is a match here
    known = {path.name: path for folder in folders for path in (todo / folder).rglob(pattern)}
    plan = BacklogMove()
    for path in sorted(path for folder in folders for path in (legacy / folder).rglob(pattern)):
        # path-name: the task id
        kept = known.get(path.name)
        if kept is None:
            plan += BacklogMove(renames=((path, todo / path.relative_to(legacy)),))
        elif kept.read_bytes() == path.read_bytes():
            plan += BacklogMove(drops=(path,))
        else:
            plan += BacklogMove(conflicts=(f"{path} and {kept} differ; keep one of them",))
    return plan
