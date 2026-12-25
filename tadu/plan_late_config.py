"""Plan what becomes of a tadu.json left in todo/ beside the backlog in .tadu/."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_move import BacklogMove
from tadu.parse_json import parse_json
from tadu.read_text_exact import read_text_exact

if TYPE_CHECKING:
    from pathlib import Path


def plan_late_config(late: Path, config: Path) -> BacklogMove:
    """Drop `late` when `config` holds all it says; else a conflict, since no rule merges them."""
    if not late.is_file():
        return BacklogMove()
    try:
        old, new = parse_json(read_text_exact(late)), parse_json(read_text_exact(config))
    except ValueError:
        old = new = None
    if isinstance(old, dict) and isinstance(new, dict):
        before, after = old.pop("categories", {}), new.pop("categories", {})
        named = isinstance(before, dict) and isinstance(after, dict)
        if named and old.items() <= new.items() and before.items() <= after.items():
            return BacklogMove(drops=(late,))
    return BacklogMove(conflicts=(f"{late} says what {config} does not; merge it by hand",))
