"""Open and recent closed items of one checkout, or the problem."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from tadu.backlog_leads_out import backlog_leads_out
from tadu.is_task_backlog import is_task_backlog
from tadu.read_open_items import read_open_items
from tadu.read_recent_log_items import read_recent_log_items
from tadu.read_task_items import read_task_items
from tadu.scan_problem import ScanProblem
from tadu.signed_in_login import SIGNED_IN_LOGIN
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.backlog_item import BacklogItem


def read_repository_items(
    root: Path, backlog: str, repository: str, cutoff: date
) -> tuple[BacklogItem, ...] | ScanProblem:
    """Open items then recent log items, or a ScanProblem when unreadable.

    For a signed-in person, a backlog that links lead out of its checkout is not read: whoever
    can push the link would show them any file of the server.
    """
    refusal = None
    if not root.is_dir():
        refusal = f"checkout {root} is not a directory"
    elif SIGNED_IN_LOGIN.get() is not None and backlog_leads_out(root, backlog):
        refusal = "not shown: a symbolic link leads its backlog out of it"
    if refusal is not None:
        return ScanProblem(repository, refusal)
    try:
        if is_task_backlog(root / backlog):
            return read_task_items(root, backlog, cutoff)
        opened = read_open_items(root, backlog, repository)
        closed = (
            () if cutoff == date.max else read_recent_log_items(root, backlog, repository, cutoff)
        )
    except UnreadableFileError as error:
        return ScanProblem(repository, str(error))
    return opened + closed
