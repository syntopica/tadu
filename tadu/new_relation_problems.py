"""Problems of the relations a change adds to a task."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from tadu.blocked_by_cycles import blocked_by_cycles
from tadu.load_task_files import load_task_files
from tadu.task_relations import task_relations

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def new_relation_problems(todo: Path, task: dict[str, object], old: TaskFile) -> tuple[str, ...]:
    """A relation to the task itself, or a blocked_by that closes a cycle, unless `old` had it.

    What the task held before is left to doctor, so a cycle that a merge made never stops the
    close or the edit that mends it.
    """
    own = str(task["id"])
    held = set(task_relations(old.task))
    added = [relation for relation in task_relations(task) if relation not in held]
    problems = [f"{key} points to the task itself" for key, target in added if target == own]
    waits = [target for key, target in added if key == "blocked_by" and target != own]
    if waits:
        # keys: duplicate ids are reported by doctor
        by_id = {str(file.task.get("id")): file for file in load_task_files(todo)[0]}
        by_id[own] = replace(old, task={**task, "blocked_by": waits})
        problems += [
            "blocked_by cycle: " + " -> ".join(cycle)
            for cycle in blocked_by_cycles(by_id)
            if own in cycle
        ]
    return tuple(problems)
