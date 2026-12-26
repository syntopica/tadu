"""The relations a moved task has in its new backlog."""

from __future__ import annotations

from tadu.task_field_kinds import TASK_ID_KEYS, TASK_ID_LIST_KEYS
from tadu.task_str import task_str
from tadu.task_strings import task_strings


def moved_relations(task: dict[str, object], new_ids: dict[str, str]) -> dict[str, object]:
    """Each relation key the task has, with the ids of the other backlog.

    A target `new_ids` does not have is left out: move_refusal decides whether it may be.
    """
    # keys: the names of the relation keys, each once
    single = {key: new_ids.get(task_str(task, key) or "", "") for key in TASK_ID_KEYS}
    # keys: the names of the relation keys, each once
    listed = {
        key: [new_ids[target] for target in task_strings(task, key) if target in new_ids]
        for key in TASK_ID_LIST_KEYS
    }
    # keys: the two sets of relation keys have none in common
    return {key: value for key, value in {**single, **listed}.items() if key in task}
