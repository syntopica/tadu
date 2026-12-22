"""Load the workspace file as its remote has it now."""

from __future__ import annotations

import tomllib
from typing import TYPE_CHECKING

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.fetched_env import FETCHED_ENV
from tadu.git_object_reader import GitObjectReader
from tadu.parse_workspace import parse_workspace
from tadu.workspace_error import WorkspaceError
from tadu.workspace_file_names import WORKSPACE_FILE

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.remote_tip import RemoteTip
    from tadu.workspace import Workspace


def fetched_workspace(directory: Path) -> tuple[Workspace, RemoteTip]:
    """Fetch the workspace's repository and parse its file from that commit.

    HistoryError when it cannot be fetched; WorkspaceError when the file is missing or not valid.
    """
    tip = fetch_remote_tip(directory)
    name = f"{tip.place}{WORKSPACE_FILE}"
    with GitObjectReader(tip.root, env=FETCHED_ENV) as reader:
        found = reader.read(f"{tip.commit}:{name}")
    if found is None:
        msg = f"{name} is not on origin/{tip.branch}"
        raise WorkspaceError(msg)
    try:
        data = tomllib.loads(found[1].decode())
    except ValueError as error:
        msg = f"{name} on origin/{tip.branch}: {error}"
        raise WorkspaceError(msg) from error
    return parse_workspace(directory, data), tip
