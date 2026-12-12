"""Every fact of the configured collections, keyed by id."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


@dataclass(frozen=True)
class FactIndex:
    """The facts with their collection, and the verified facts that supersede each id."""

    collections: tuple[FactCollection, ...]
    facts: dict[str, tuple[FactCollection, dict[str, object]]]
    successors: dict[str, tuple[str, ...]]
