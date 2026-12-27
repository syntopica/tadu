"""Find the task that `tadu list --parent` names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.list_parent_error import ListParentError
from tadu.scope_task_ids import scope_task_ids
from tadu.several_match import several_match
from tadu.task_id_pattern import TASK_ID_PATTERN
from tadu.task_key_problem import task_key_problem

if TYPE_CHECKING:
    from tadu.card import Card
    from tadu.scope import Scope


def resolve_parent(cards: tuple[Card, ...], key: str, scope: Scope) -> tuple[str | None, str]:
    """(repository or None for any, full task id); ListParentError unless `key` names one task.

    `key` is an id, a unique prefix of it, or either after the `<repository>:` that list prints.
    A parent whose own card is not loaded, such as a closed one under --open, is known from its
    file or its children. A full id is always taken: its task may be in a repository not read.
    """
    label, qualified, task_id = key.rpartition(":")
    repository = label if qualified else None
    if TASK_ID_PATTERN.match(task_id):
        return repository, task_id
    problem = task_key_problem(task_id)
    if problem:
        msg = f"--parent {key}: {problem}"
        raise ListParentError(msg)
    known = {
        found
        for card in cards
        if repository in (None, card.repository)
        for found in (
            card.item.key,
            *(target for kind, target in card.item.extras.relations if kind == "parent"),
        )
        if found.startswith(task_id)
    }
    known.update(i for i in scope_task_ids(scope, repository) if i.startswith(task_id))
    if len(known) == 1:
        return repository, known.pop()
    msg = f"--parent {key}: no such task"
    if known:
        msg = f"--parent {key}: {several_match(sorted(known), 'tasks')}"
    raise ListParentError(msg)
