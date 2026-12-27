"""Find the symbolic links in a task backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.linked_paths import linked_paths

if TYPE_CHECKING:
    from pathlib import Path


def linked_folder_findings(todo: Path) -> tuple[Finding, ...]:
    """A J027 error per link: no command writes to a backlog that has one."""
    message = "a symbolic link; no command changes this backlog until what it points to replaces it"
    return tuple(Finding("J027", "error", str(link), 0, message) for link in linked_paths(todo))
