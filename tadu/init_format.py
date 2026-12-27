"""Which backlog format `tadu init` works on."""

from __future__ import annotations

from pathlib import Path

from tadu.is_task_backlog import is_task_backlog


def init_format(given: str | None, path: str) -> str:
    """--format, else 2; a repository whose only backlog is a TODO.md stays on format 1.

    NewerFormatError for a backlog of a newer tadu, whatever was given.
    """
    root = Path(path)
    tasks = is_task_backlog(root)
    if given is not None:
        return given
    return "1" if (root / "TODO.md").is_file() and not tasks else "2"
