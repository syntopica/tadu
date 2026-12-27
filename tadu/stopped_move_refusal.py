"""Say that a stopped move left a task in another repository."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.parse_json import parse_json
from tadu.short_task_id import short_task_id
from tadu.stopped_move_path import stopped_move_path
from tadu.task_folder_files import task_folder_files
from tadu.tool_call import TOOL_CALL

if TYPE_CHECKING:
    from tadu.move_group import MoveGroup


def stopped_move_refusal(group: MoveGroup, task_id: str) -> str | None:
    """How to solve a copy that an earlier move, to a third backlog, left there; None without one.

    The state file is this machine's alone, so a move stopped on another one is not known here.
    A tool call is not told where the copy is: that backlog may be outside the server's scope.
    The copy is only found, not read, so a damaged one gets the same answer.
    """
    try:
        saved = parse_json(stopped_move_path(group.source, task_id).read_text(encoding="utf-8"))
    except (OSError, RuntimeError, ValueError):
        return None
    to = saved.get("to") if isinstance(saved, dict) else None
    if not isinstance(to, str) or Path(to) == group.target.resolve():
        return None
    copy = next(iter(task_folder_files(Path(to), group.new_ids[task_id])), None)
    if copy is None:
        return None
    where = str(Path(to).parent)
    solve = f"finish it with that repository as --to, or delete {copy} to move the task elsewhere"
    if TOOL_CALL.get():
        where = "another repository"
        solve = "run tadu move on the command line, which says how to solve it"
    return f"a move of {short_task_id(group.source, task_id)} to {where} stopped halfway: {solve}"
