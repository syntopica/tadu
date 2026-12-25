"""Whether the task backlog checks apply to a repository root."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.checkout_top import checkout_top
from tadu.find_fact_manifests import find_fact_manifests
from tadu.lacks_todo_config import lacks_todo_config
from tadu.todo_layout import TODO_CONFIG, TODO_DIRS

if TYPE_CHECKING:
    from pathlib import Path

_BACKLOG_FILES = (*(f"{name}/{TODO_CONFIG}" for name in TODO_DIRS), "TODO.md", "TODO_LOG.md")


def task_checks_apply(root: Path) -> bool:
    """False only for a root with no backlog file whose checkout holds a fact collection."""
    if any((root / name).is_file() for name in _BACKLOG_FILES) or lacks_todo_config(root):
        return True
    top = checkout_top(root) if root.is_dir() else None
    return top is None or not find_fact_manifests(top)
