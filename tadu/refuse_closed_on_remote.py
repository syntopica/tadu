"""Refuse to link an existing task that the remote has closed, whatever this checkout says."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.linked_task import LinkedTask
from tadu.remote_reader import RemoteReader
from tadu.task_command_error import TaskCommandError

if TYPE_CHECKING:
    import argparse

    from tadu.local_config import LocalConfig
    from tadu.workspace import Workspace


def refuse_closed_on_remote(
    args: argparse.Namespace, workspace: Workspace, local: LocalConfig, task_id: str
) -> None:
    """TaskCommandError for a `--task` done or cancelled there; one not there yet passes."""
    if args.task is None:
        return
    repository = args.repository
    state = RemoteReader(workspace, local).task(LinkedTask(repository, task_id, None)).state
    if state in ("done", "cancelled"):
        msg = f"{task_id} is {state} on the remote of {repository}: pull that checkout; "
        raise TaskCommandError(msg + "only an open task can be linked")
