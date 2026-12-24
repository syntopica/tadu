"""Find the task that `tadu list --parent` names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.list_parent_error import ListParentError
from tadu.short_keys import MIN_LENGTH
from tadu.task_id_pattern import TASK_ID_PATTERN

if TYPE_CHECKING:
    from tadu.card import Card


def resolve_parent(cards: tuple[Card, ...], key: str) -> tuple[str | None, str]:
    """(repository or None for any, full task id); ListParentError unless `key` names one task.

    `key` is an id, a unique prefix of it, or either after the `<repository>:` that list prints.
    A parent whose own card is not loaded, such as a closed one under --open, is known from its
    children. A full id is always taken, as such a parent may have no child left to list.
    """
    label, qualified, task_id = key.rpartition(":")
    repository = label if qualified else None
    if TASK_ID_PATTERN.match(task_id):
        return repository, task_id
    if not task_id.startswith("t-") or len(task_id) < MIN_LENGTH:
        msg = f"--parent {key}: give a task id, or at least its first {MIN_LENGTH} characters"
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
    if len(known) == 1:
        return repository, known.pop()
    msg = f"--parent {key}: no such task"
    if known:
        msg = f"--parent {key} is ambiguous: {', '.join(sorted(known))}"
    raise ListParentError(msg)
