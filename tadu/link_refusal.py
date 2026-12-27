"""Refuse backlog folders that symbolic links lead out of."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.linked_paths import linked_paths

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


def link_refusal(root: Path, folders: Iterable[Path]) -> str | None:
    """Why the folders below `root` are not written to: one is a link, or holds one. Or None.

    A write through a link changes a file outside the repository, or one another repository
    writes under its own lock.
    """
    link = next((link for folder in folders for link in linked_paths(folder)), None)
    if link is None:
        return None
    name = link.relative_to(root).as_posix()
    return f"{name} is a symbolic link; replace it with what it points to"
