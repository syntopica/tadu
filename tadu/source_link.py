"""Which tasks one item of another system became."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask


@dataclass(frozen=True)
class SourceLink:
    """`name` is its file in source-links/; `released` is the day it stopped counting."""

    name: str
    source: str
    revision: str
    tasks: tuple[LinkedTask, ...]
    released: str | None
