"""Find the tasks a move takes and the ids they get."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.move_group import MoveGroup
from tadu.move_source import move_source
from tadu.moved_before import moved_before
from tadu.moved_copy import moved_copy
from tadu.stable_task_id import stable_task_id
from tadu.task_relations import task_relations

if TYPE_CHECKING:
    from pathlib import Path


def find_move_group(source: Path, target: Path, keys: list[str]) -> MoveGroup:
    """The tasks the keys name, each once; TaskCommandError when one is not there or not open.

    A task an earlier run already moved there is passed over while another one is left, so the
    same command finishes a group that stopped halfway.
    """
    left = [key for key in keys if not moved_before(source, target, key)] or keys[:1]
    files = [move_source(source, key) for key in left]
    # keys: a task named twice is moved once
    found = {str(opened.task["id"]): (opened, recorded) for opened, recorded in files}
    # keys: the ids of the dictionary above
    new_ids = {task_id: stable_task_id("move", task_id) for task_id in found}
    for opened, _ in files:
        for _, related in task_relations(opened.task):
            there = stable_task_id("move", related)
            if related not in new_ids and moved_copy(target, there) is not None:
                # keys: the same task always gets the same id
                new_ids[related] = there
    return MoveGroup(source, target, found, new_ids)
