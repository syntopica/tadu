"""Read the one file a fetched commit has for a task."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.fetched_env import FETCHED_ENV
from tadu.git_object_reader import GitObjectReader
from tadu.parse_task_text import parse_task_text
from tadu.remote_task import RemoteTask
from tadu.remote_task_problem import remote_task_problem
from tadu.task_file_error import TaskFileError

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask
    from tadu.remote_tip import RemoteTip

_STATES = {"done": "done", "cancelled": "cancelled"}


def remote_task_at(tip: RemoteTip, path: str, linked: LinkedTask) -> RemoteTask:
    """The task at `path`, as remote_task_files writes it; unreadable with the reason."""
    folder, _, inside = path.partition("//")
    with GitObjectReader(tip.root, env=FETCHED_ENV) as reader:
        found = reader.read(f"{tip.commit}:{folder}/{inside}")
    try:
        file = parse_task_text(Path(inside), found[1].decode() if found else "")
    except UnicodeDecodeError:
        problem: str | None = "not valid UTF-8"
    except TaskFileError as error:
        problem = error.reason
    else:
        problem = remote_task_problem(file, linked)
        if problem is None:
            return RemoteTask(_STATES.get(str(file.task["state"]), "open"), None)
    return RemoteTask("unreadable", f"{folder}/{inside}: {problem}")
