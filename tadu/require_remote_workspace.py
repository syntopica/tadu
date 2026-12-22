"""Refuse a fetched commit that no longer holds the workspace."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fetched_env import FETCHED_ENV
from tadu.git_object_reader import GitObjectReader
from tadu.history_error import HistoryError
from tadu.workspace_file_names import WORKSPACE_FILE

if TYPE_CHECKING:
    from tadu.remote_tip import RemoteTip


def require_remote_workspace(tip: RemoteTip) -> None:
    """HistoryError unless the workspace file is in `tip`'s folder; it is not parsed."""
    name = f"{tip.place}{WORKSPACE_FILE}"
    with GitObjectReader(tip.root, env=FETCHED_ENV) as reader:
        found = reader.read(f"{tip.commit}:{name}")
    if found is None:
        msg = f"the link was not published: {name} is not on origin/{tip.branch}"
        raise HistoryError(msg)
