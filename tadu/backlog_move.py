"""What moving a backlog from todo/ to .tadu/ does."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class BacklogMove:
    """Renames, files .tadu/ already holds, and what a person must settle first."""

    renames: tuple[tuple[Path, Path], ...] = ()
    drops: tuple[Path, ...] = ()
    conflicts: tuple[str, ...] = ()

    def __add__(self, other: BacklogMove) -> BacklogMove:
        """Both plans as one, this one's steps first."""
        return BacklogMove(
            self.renames + other.renames,
            self.drops + other.drops,
            self.conflicts + other.conflicts,
        )

    def __bool__(self) -> bool:
        """False when there is nothing to move."""
        return bool(self.renames or self.drops or self.conflicts)
