"""Say that a stopped move left a task in another repository."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.moved_copy import moved_copy
from tadu.parse_json import parse_json
from tadu.short_task_id import short_task_id
from tadu.stopped_move_path import stopped_move_path

if TYPE_CHECKING:
    from tadu.move_group import MoveGroup


def stopped_move_refusal(group: MoveGroup, task_id: str) -> str | None:
    """How to solve a copy that an earlier move, to a third backlog, left there; None without one.

    The state file is this machine's alone, so a move stopped on another one is not known here.
    """
    try:
        saved = parse_json(stopped_move_path(group.source, task_id).read_text(encoding="utf-8"))
    except (OSError, RuntimeError, ValueError):
        return None
    to = saved.get("to") if isinstance(saved, dict) else None
    if not isinstance(to, str) or Path(to) == group.target.resolve():
        return None
    copy = moved_copy(Path(to), group.new_ids[task_id])
    if copy is None:
        return None
    return (
        f"a move of {short_task_id(group.source, task_id)} to {Path(to).parent} stopped halfway: "
        f"finish it with that repository as --to, or delete {copy.path} to move the task elsewhere"
    )
