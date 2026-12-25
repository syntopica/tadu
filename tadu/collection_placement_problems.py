"""Where a fact collection may not sit (K002)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import TODO_CONFIG, TODO_DIRS

if TYPE_CHECKING:
    from pathlib import Path

_BACKLOG_FILE = "TODO.md"


def collection_placement_problems(
    top: Path, manifests: tuple[Path, ...]
) -> tuple[tuple[Path, str], ...]:
    """Each manifest placed inside a todo folder, inside another collection, or over a task backlog."""
    problems: list[tuple[Path, str]] = []
    for manifest in sorted(manifests):
        folder = manifest.parent
        parts = folder.relative_to(top).parts
        problems.extend((manifest, f"inside {name}/") for name in TODO_DIRS if name in parts)
        problems.extend(
            (manifest, f"inside the collection at {other.parent.relative_to(top).as_posix()}")
            for other in sorted(manifests)
            if other.parent in folder.parents
        )
        names = (_BACKLOG_FILE, *(f"{name}/{TODO_CONFIG}" for name in TODO_DIRS))
        backlogs = [found for name in names for found in folder.rglob(name)]
        problems.extend(
            (manifest, f"contains a task backlog at {b.relative_to(top).as_posix()}")
            for b in sorted(backlogs)
        )
    return tuple(problems)
