"""The findings and checks of the configured collections, beside their facts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_index import FactIndex


@dataclass(frozen=True)
class RecordIndex:
    """Facts, then findings and checks by id with their collection, and what corrects each finding."""

    facts: FactIndex
    findings: dict[str, tuple[FactCollection, dict[str, object]]]
    checks: dict[str, tuple[FactCollection, dict[str, object]]]
    corrected: dict[str, tuple[str, ...]]
