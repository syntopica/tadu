"""Load the shared workspace file of a directory."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.parse_workspace import parse_workspace
from tadu.read_toml import read_toml
from tadu.visible_repositories import VISIBLE_REPOSITORIES
from tadu.visible_workspace import visible_workspace
from tadu.workspace_file_names import WORKSPACE_FILE

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.workspace import Workspace


def load_workspace(directory: Path) -> Workspace:
    """Parse the workspace file; cross-reference problems come back in one error.

    Inside a tool call of a board that signs people in (VISIBLE_REPOSITORIES), only what the
    person may see; the file is checked whole first.
    """
    workspace = parse_workspace(directory, read_toml(directory / WORKSPACE_FILE))
    visible = VISIBLE_REPOSITORIES.get()
    return workspace if visible is None else visible_workspace(workspace, visible)
