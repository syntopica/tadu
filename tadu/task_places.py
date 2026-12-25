"""Every place a task file can have been in."""

from __future__ import annotations

from pathlib import PurePosixPath

from tadu.task_todo_folder import task_todo_folder
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TODO_DIRS


def task_places(path: str, closed: tuple[str, ...]) -> tuple[str, ...]:
    """The task's file in open/, closed/, its archive years and months, and `path` where it is.

    Each in both folders a backlog can have been in, so its history goes on across the move.

    The archive folders come from `closed`, the days (YYYY-MM-DD) the task was closed on: only a
    closed task is archived, under that day. `path` is added when a hand put the file elsewhere.
    Exact paths, not a pattern: git then looks up one name per folder instead of matching every
    file of every commit, which keeps history fast in a backlog of thousands of tasks.
    """
    backlog = PurePosixPath(task_todo_folder(path)).parent
    # path-name: the task id, which names its file in every folder
    name = PurePosixPath(path).name
    folders: list[PurePosixPath] = []
    for todo in (backlog / folder for folder in TODO_DIRS):
        folders += [todo / OPEN_DIR, todo / CLOSED_DIR]
        for day in closed:
            year = todo / ARCHIVE_DIR / day[:4]
            folders += [year, year / day[5:7]]
    # keys: two closes in one month share their folders, on purpose
    return tuple(dict.fromkeys([*((folder / name).as_posix() for folder in folders), path]))
