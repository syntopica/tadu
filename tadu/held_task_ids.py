"""Resolve the ids a change removes from a relation."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.resolve_task_ids import resolve_task_ids
from tadu.short_keys import MIN_LENGTH

if TYPE_CHECKING:
    from pathlib import Path


def held_task_ids(todo: Path, keys: list[str], held: list[str]) -> list[str]:
    """The full id of each key, looked up in the relation first and in the backlog after.

    A relation may hold the id of a task that no longer exists (doctor's J012), and removing it
    must not need that task. TaskCommandError when a key names no task or several.
    """
    found: list[str] = []
    for key in keys:
        same = [task_id for task_id in held if len(key) >= MIN_LENGTH and task_id.startswith(key)]
        found += same if len(same) == 1 else resolve_task_ids(todo, [key])
    return found
