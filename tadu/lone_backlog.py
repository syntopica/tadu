"""A repository read as a workspace of its own."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.holds_backlog import holds_backlog
from tadu.workspace_file_names import WORKSPACE_FILE

if TYPE_CHECKING:
    from pathlib import Path


def lone_backlog(directory: Path) -> bool:
    """True when the directory holds a backlog and no workspace file.

    It then stands for a workspace of that one repository (see load_workspace).
    """
    return not (directory / WORKSPACE_FILE).exists() and holds_backlog(directory)
