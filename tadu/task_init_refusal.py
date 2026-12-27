"""Say why a task backlog cannot start in a repository."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.is_blocked_target import is_blocked_target
from tadu.link_refusal import link_refusal
from tadu.todo_folder import todo_folder
from tadu.todo_layout import TODO_CONFIG

if TYPE_CHECKING:
    from pathlib import Path


def task_init_refusal(root: Path) -> str | None:
    """The reason: a TODO.md, something else in the place of .tadu/, or a link. None when free."""
    if (root / "TODO.md").is_file():
        return f"{root / 'TODO.md'}: exists; run tadu migrate to convert it"
    folder = todo_folder(root)
    if refusal := link_refusal(root, [folder]):
        return f"tadu init: {refusal}"
    target = folder / TODO_CONFIG
    if (folder.exists() and not folder.is_dir()) or is_blocked_target(target):
        return f"{target}: not a regular file; fix by hand"
    return None
