"""The stored value of a one-value task field a command line gives as text."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.given_category import given_category
from tadu.is_short_number import is_short_number
from tadu.resolve_task_ids import resolve_task_ids
from tadu.task_field_kinds import TASK_ID_KEYS

if TYPE_CHECKING:
    from pathlib import Path


def task_single_value(todo: Path, key: str, value: str) -> str | int:
    """A relation's full id, a category's slug, an estimate's number, else the text."""
    if key in TASK_ID_KEYS:
        return resolve_task_ids(todo, [value])[0]
    if key == "category":
        return given_category(todo, value)
    return int(value) if key == "estimate" and is_short_number(value) else value
