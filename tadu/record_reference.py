"""Resolve what a finding points at."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_record_kind import CHECK_KIND
from tadu.fact_write_error import FactWriteError
from tadu.finding_record_kind import FINDING_KIND
from tadu.named_fact_id import named_fact_id
from tadu.named_record_id import named_record_id

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def record_reference(index: RecordIndex, collection: FactCollection, key: str, text: str) -> str:
    """The full id `text` names under `facts`, `checks` or `corrects`; any other text unchanged.

    FactUsageError for an id nothing has; FactWriteError to correct a finding twice.
    """
    if key == "facts":
        return named_fact_id(index.facts, text)
    if key == "checks":
        return named_record_id(index.checks, CHECK_KIND, text)
    if key != "corrects":
        return text
    own = [i for i, (c, _) in index.findings.items() if c.directory.samefile(collection.directory)]
    found = named_record_id(own, FINDING_KIND, text)
    if index.corrected.get(found):
        msg = f"corrects: {index.corrected[found][0]} already corrects {found}"
        raise FactWriteError((msg,))
    return found
