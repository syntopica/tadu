"""Say why an instruction file is not a place for the rule block."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.is_backlog_target import is_backlog_target
from tadu.is_blocked_target import is_blocked_target
from tadu.resolve_inside_root import resolve_inside_root

if TYPE_CHECKING:
    from pathlib import Path


def sync_target_refusal(candidate: Path, root: Path) -> str | None:
    """The reason, found before the file is read; None for a file, or for a free place."""
    if is_blocked_target(candidate):
        return f"{candidate}: not a regular file; fix by hand"
    target = resolve_inside_root(candidate, root)
    if target is None:
        return f"{candidate}: refusing to write outside {root}"
    if is_backlog_target(target, root):
        return f"{candidate}: part of the backlog, not an instruction file"
    return None
