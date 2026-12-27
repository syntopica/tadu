"""Where a task's file can have been."""

from __future__ import annotations

from glob import escape
from pathlib import PurePosixPath

from tadu.history_source import HistorySource
from tadu.task_todo_folder import task_todo_folder
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TODO_DIRS


def task_places(path: str) -> tuple[str, ...]:
    """Pathspecs of the task's file: in open/, in closed/, anywhere in archive/, and `path`.

    Each in both folders a backlog can have been in, so its history goes on across the move.
    The archive is searched by the file's name, because nothing in a task that was reopened
    has to say when it was archived. `path` is added when a hand put the file elsewhere.
    """
    backlog = PurePosixPath(task_todo_folder(path)).parent
    # path-name: the task id, which names its file in every folder
    name = PurePosixPath(path).name
    places: list[str] = []
    for todo in (backlog / folder for folder in TODO_DIRS):
        places += [
            HistorySource.pathspec((todo / OPEN_DIR / name).as_posix()),
            HistorySource.pathspec((todo / CLOSED_DIR / name).as_posix()),
            f":(glob){escape((todo / ARCHIVE_DIR).as_posix())}/**/{escape(name)}",
        ]
    return (*places, HistorySource.pathspec(path))
