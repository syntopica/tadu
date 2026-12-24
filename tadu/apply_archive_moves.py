"""Carry out the moves of the archive command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import ARCHIVE_DIR

if TYPE_CHECKING:
    from pathlib import Path


def apply_archive_moves(todo: Path, moves: tuple[tuple[Path, Path], ...]) -> None:
    """Move each file unchanged, then drop the archive folders left empty."""
    for source, target in moves:
        # writes: archive moves inside one task backlog, planned and shown before --write
        target.parent.mkdir(parents=True, exist_ok=True)
        # writes: archive moves inside one task backlog, planned and shown before --write
        source.replace(target)
    for folder in sorted((todo / ARCHIVE_DIR).rglob("*"), reverse=True):
        if folder.is_dir() and not any(folder.iterdir()):
            # writes: archive moves inside one task backlog, planned and shown before --write
            folder.rmdir()
