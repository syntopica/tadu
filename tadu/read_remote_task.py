"""Say what a fetched commit holds for one linked task."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.remote_task import RemoteTask
from tadu.remote_task_at import remote_task_at

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask
    from tadu.remote_tip import RemoteTip


def read_remote_task(
    tip: RemoteTip, files: dict[str, tuple[str, ...]], linked: LinkedTask
) -> RemoteTask:
    """Done or cancelled only for one valid marked file in its place; any doubt is unreadable.

    `files` is what remote_task_files gave for the task's backlog at this tip.
    """
    paths = files.get(linked.task, ())
    if not paths:
        return RemoteTask("absent", None)
    if len(paths) > 1:
        named = ", ".join(path.replace("//", "/") for path in paths)
        return RemoteTask("unreadable", f"{len(paths)} files have the id: {named}")
    return remote_task_at(tip, paths[0], linked)
