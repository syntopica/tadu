"""Sort key that puts the most pressing card first."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from tadu.priority_rank import priority_rank
from tadu.task_priorities import TASK_PRIORITIES
from tadu.todo_layout import TASK_SUFFIX

if TYPE_CHECKING:
    from tadu.card import Card

COLUMN_RANK = {"in_progress": 0, "ready": 1, "backlog": 2}


def attention_order(card: Card) -> tuple[int, date, int]:
    """Priority, earliest due or check date, then column. Unprioritized Markdown items go last.

    Started work comes before ready work, and ready before the backlog.
    """
    fields = card.item.fields
    rank = priority_rank(fields.priority)
    if fields.priority is None and not card.item.path.endswith(TASK_SUFFIX):
        rank = len(TASK_PRIORITIES)
    day = min((d for d in (fields.due, fields.check_on) if d is not None), default=date.max)
    return rank, day, COLUMN_RANK.get(card.column, len(COLUMN_RANK))
