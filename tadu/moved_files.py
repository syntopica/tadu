"""List the files a backlog move touches."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.backlog_move import BacklogMove


def moved_files(plan: BacklogMove) -> list[tuple[Path, Path]]:
    """Each file and where it goes; a folder that moves whole gives every file in it."""
    pairs: list[tuple[Path, Path]] = []
    for source, target in plan.renames:
        if source.is_dir():
            files = sorted(path for path in source.rglob("*") if path.is_file())
            pairs += [(path, target / path.relative_to(source)) for path in files]
        else:
            pairs.append((source, target))
    return pairs
