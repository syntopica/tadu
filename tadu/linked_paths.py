"""Find the symbolic links in a folder."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def linked_paths(folder: Path) -> list[Path]:
    """`folder` itself when it is a link, else each link below it, at any depth."""
    if folder.is_symlink():
        return [folder]
    return sorted(path for path in folder.rglob("*") if path.is_symlink())
