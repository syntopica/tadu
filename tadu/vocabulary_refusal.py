"""Say which names of a task a backlog does not declare."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.declared_vocabulary import declared_vocabulary
from tadu.read_todo_config import read_todo_config
from tadu.task_str import task_str

if TYPE_CHECKING:
    from pathlib import Path


def vocabulary_refusal(todo: Path, task: dict[str, object]) -> str | None:
    """The options that give a declared category, type and milestone; None when all are."""
    problems = []
    for key, names in declared_vocabulary(read_todo_config(todo)).items():
        value = task_str(task, key)
        if value and value not in names:
            leave_out = " ('' leaves it out)" if key == "milestone" else ""
            known = ", ".join(sorted(names)) or "none"
            problems.append(
                f"{key} {value} is not declared there; give --{key}{leave_out}: {known}"
            )
    return "; ".join(problems) or None
