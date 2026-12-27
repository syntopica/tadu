"""Load the shared workspace file of a directory."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.lone_backlog import lone_backlog
from tadu.parse_workspace import parse_workspace
from tadu.read_toml import read_toml
from tadu.repository_entry import RepositoryEntry
from tadu.visible_repositories import VISIBLE_REPOSITORIES
from tadu.visible_workspace import visible_workspace
from tadu.workspace import Workspace
from tadu.workspace_error import WorkspaceError
from tadu.workspace_file_names import WORKSPACE_FILE

if TYPE_CHECKING:
    from pathlib import Path


def load_workspace(directory: Path) -> Workspace:
    """Parse the workspace file; cross-reference problems come back in one error.

    A repository without that file is a workspace of itself alone, under its directory's name.
    Inside a tool call of a board that signs people in (VISIBLE_REPOSITORIES), only what the
    person may see; the file is checked whole first.
    """
    path = directory / WORKSPACE_FILE
    if lone_backlog(directory):
        # path-name: the key shown for the only repository there is
        alone = RepositoryEntry(directory.resolve().name, None)
        workspace = Workspace(directory, (alone,), (), (), ())
    elif path.exists():
        workspace = parse_workspace(directory, read_toml(path))
    else:
        msg = f"{directory}: no {WORKSPACE_FILE} and no backlog; `tadu init` starts one"
        raise WorkspaceError(msg)
    visible = VISIBLE_REPOSITORIES.get()
    return workspace if visible is None else visible_workspace(workspace, visible)
