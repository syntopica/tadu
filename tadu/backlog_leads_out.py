"""Tell whether symbolic links lead a backlog out of its checkout."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_file_names import BACKLOG_FILE_NAMES
from tadu.log_archive_layout import LOG_ARCHIVE_DIR
from tadu.path_leads_out import path_leads_out
from tadu.todo_folder import todo_folder

if TYPE_CHECKING:
    from pathlib import Path


def backlog_leads_out(root: Path, backlog: str) -> bool:
    """Whether a file or folder of the backlog in `backlog` is really outside `root`."""
    top = root.resolve()
    directory = top / backlog
    places = [directory / name for name in BACKLOG_FILE_NAMES]
    places += [todo_folder(directory), directory.joinpath(*LOG_ARCHIVE_DIR)]
    return any(path_leads_out(top, place) for place in places)
