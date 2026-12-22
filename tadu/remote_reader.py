"""Read linked tasks from their repositories' remotes, each repository fetched once."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.read_remote_task import read_remote_task
from tadu.remote_task import RemoteTask
from tadu.remote_task_files import remote_task_files

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask
    from tadu.local_config import LocalConfig
    from tadu.remote_tip import RemoteTip
    from tadu.workspace import Workspace

# what reading one repository can raise; it must not stop the links of the others
_FAILURES = (HistoryError, OSError, RuntimeError, ValueError)


class RemoteReader:
    """The workspace says which remote, branch and folder; this machine only where the clone is."""

    def __init__(self, workspace: Workspace, local: LocalConfig) -> None:
        """Nothing is fetched yet."""
        # keys: the keys of a workspace are unique
        self._entries = {entry.key: entry for entry in workspace.repositories}
        self._paths = local.paths
        self._read: dict[str, tuple[RemoteTip, dict[str, tuple[str, ...]]] | str] = {}

    def task(self, linked: LinkedTask) -> RemoteTask:
        """What the remote has for the task; unreadable with the reason when that is not known."""
        key = linked.repository
        if key not in self._read:
            self._read[key] = self._fetch(key)
        found = self._read[key]
        if isinstance(found, str):
            return RemoteTask("unreadable", found)
        try:
            return read_remote_task(*found, linked)
        except _FAILURES as error:
            return RemoteTask("unreadable", f"{key}: {error}")

    def _fetch(self, key: str) -> tuple[RemoteTip, dict[str, tuple[str, ...]]] | str:
        entry, checkout = self._entries.get(key), self._paths.get(key)
        if entry is None:
            return f"{key}: not in the workspace"
        if checkout is None:
            return f"{key}: no checkout on this machine"
        try:
            tip = fetch_remote_tip(checkout, entry.remote, entry.branch)
            return tip, remote_task_files(tip, entry.backlog)
        except _FAILURES as error:
            return f"{key}: {error}"
