"""Tell whether symbolic links lead a backlog out of its checkout."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_file_names import BACKLOG_FILE_NAMES
from tadu.linked_paths import linked_paths
from tadu.log_archive_layout import LOG_ARCHIVE_DIR
from tadu.todo_folder import todo_folder

if TYPE_CHECKING:
    from pathlib import Path


def backlog_leads_out(root: Path, backlog: str) -> bool:
    """Whether a file or folder of the backlog in `backlog` is really outside `root`."""
    top = root.resolve()
    directory = top / backlog
    folders = (todo_folder(directory), directory.joinpath(*LOG_ARCHIVE_DIR))
    places = [directory / name for name in BACKLOG_FILE_NAMES]
    places += [*folders, *(link for folder in folders for link in linked_paths(folder))]
    return any(not place.resolve().is_relative_to(top) for place in places)
