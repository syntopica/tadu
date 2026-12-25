"""Move a task backlog from todo/, where tadu 0.2 kept it, to .tadu/."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.apply_backlog_move import apply_backlog_move
from tadu.counted import counted
from tadu.ignored_move_refusal import ignored_move_refusal
from tadu.new_folder_refusal import new_folder_refusal
from tadu.todo_layout import LEGACY_TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.backlog_move import BacklogMove


def run_move(root: Path, plan: BacklogMove, *, write: bool) -> int:
    """Print the plan; with `write`, apply it. Exit 2, moving nothing, when something refuses."""
    refusal = new_folder_refusal(root, f"{LEGACY_TODO_DIR}/open/t-new.json") or (
        ignored_move_refusal(root, plan)
    )
    problems = (refusal, *plan.conflicts) if refusal else plan.conflicts
    for problem in problems:
        print(f"tadu migrate: {root}: {problem}", file=sys.stderr)
    if problems:
        return 2
    verb = "" if write else "would "
    for source, target in plan.renames:
        print(
            f"tadu migrate: {verb}move {source.relative_to(root).as_posix()} "
            f"to {target.relative_to(root).as_posix()}"
        )
    if plan.drops:
        copies = counted(len(plan.drops), "copy", "copies")
        print(f"tadu migrate: {verb}remove {copies} of what .tadu/ already holds")
    if not write:
        print("tadu migrate: dry run: add --write")
        return 0
    apply_backlog_move(root, plan)
    print("tadu migrate: commit the old and the new paths together; run tadu sync --write")
    return 0
