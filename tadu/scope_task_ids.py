"""List the id of every task file in scope."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.scope_roots import scope_roots
from tadu.task_folder_files import task_folder_files
from tadu.todo_folder import todo_folder

if TYPE_CHECKING:
    from tadu.scope import Scope


def scope_task_ids(scope: Scope, label: str | None = None) -> tuple[str, ...]:
    """The ids the file names carry, open, closed and archived; only `label`'s when given.

    Files are listed, never read, so a command that loads part of the tasks still knows which
    id prefixes name one task.
    """
    return tuple(
        path.stem  # path-name: a task file is named after its id
        for key, root in scope_roots(scope).items()
        if label in (None, key)
        for path in task_folder_files(todo_folder(root), "t-*")
    )
