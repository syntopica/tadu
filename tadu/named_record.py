"""The fact, finding or check a command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_record_kind import CHECK_KIND
from tadu.finding_record_kind import FINDING_KIND
from tadu.named_fact_id import named_fact_id
from tadu.named_record_id import named_record_id

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def named_record(index: RecordIndex, text: str) -> tuple[FactCollection, dict[str, object]]:
    """The one that `text`, an id or a unique prefix, names; FactUsageError for none or several."""
    if text.startswith(FINDING_KIND.prefix):
        return index.findings[named_record_id(index.findings, FINDING_KIND, text)]
    if text.startswith(CHECK_KIND.prefix):
        return index.checks[named_record_id(index.checks, CHECK_KIND, text)]
    return index.facts.facts[named_fact_id(index.facts, text)]
