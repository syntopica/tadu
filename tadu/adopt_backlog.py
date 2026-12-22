"""The backlog `tadu adopt` writes a task in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.task_backlog_dir import task_backlog_dir

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.repository_entry import RepositoryEntry


def adopt_backlog(checkout: Path, entry: RepositoryEntry) -> Path:
    """The backlog's root, in a checkout whose remote answers: a link is of no use without one.

    HistoryError when the remote cannot be fetched, TaskCommandError for a format 1 backlog.
    """
    try:
        fetch_remote_tip(checkout, entry.remote, entry.branch)
    except HistoryError as error:
        msg = f"repository {entry.key}: {error}"
        raise HistoryError(msg) from error
    root = (checkout / entry.backlog).resolve()
    task_backlog_dir(str(root))
    return root
