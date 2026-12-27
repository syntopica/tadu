"""Which backlog format `tadu init` works on."""

from __future__ import annotations

from pathlib import Path

from tadu.is_task_backlog import is_task_backlog


def init_format(given: str | None, path: str) -> str:
    """--format, else 2; a repository whose only backlog is a TODO.md stays on format 1."""
    if given is not None:
        return given
    root = Path(path)
    return "1" if (root / "TODO.md").is_file() and not is_task_backlog(root) else "2"
