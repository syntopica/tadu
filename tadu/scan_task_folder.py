"""Find the task files under one folder with their file status."""

from __future__ import annotations

import os
import stat
from typing import TYPE_CHECKING

from tadu.entry_status import entry_status
from tadu.todo_layout import TASK_SUFFIX
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    from pathlib import Path


def scan_task_folder(folder: Path, prefix: str = "") -> dict[str, os.stat_result]:
    """Path below the folder (with "/") -> os.stat_result, for every task file; empty when missing.

    UnreadableFileError when a folder is there and cannot be listed.

    One stat per file is what lets the item cache prove an entry is still current. A file another
    command moved meanwhile is left out; a link to nothing has the status of the link, and
    reading it says what is wrong. A folder reached through a link is not entered.
    """
    found: dict[str, os.stat_result] = {}
    try:
        entries = list(os.scandir(folder))
    except FileNotFoundError:
        return found
    except OSError as error:
        raise UnreadableFileError(folder, error.strerror or str(error)) from error
    for entry in entries:
        # path-name: entries of one folder, joined into a path relative to the backlog root
        name = prefix + entry.name
        status = entry_status(entry)
        if status is None:
            continue
        if stat.S_ISDIR(status.st_mode):
            if not entry.is_symlink():
                # path-name: entries of one folder, joined into a path relative to the root
                found.update(scan_task_folder(folder / entry.name, name + "/"))
        # path-name: entries of one folder, joined into a path relative to the backlog root
        elif entry.name.endswith(TASK_SUFFIX):
            # keys: relative paths inside one backlog root, unique
            found[name] = status
    return found
