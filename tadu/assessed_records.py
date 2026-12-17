"""Every record in the list of what needs another look."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.assess_record import assess_record
from tadu.collection_assessments import collection_assessments
from tadu.collection_in_scope import collection_in_scope

if TYPE_CHECKING:
    from datetime import date

    from tadu.assessed_record import AssessedRecord
    from tadu.record_index import RecordIndex


def assessed_records(index: RecordIndex, directory: str, today: date) -> tuple[AssessedRecord, ...]:
    """The facts, findings and checks of the collections that `directory` asks for."""
    # keys: each collection has its own directory
    opinions = {
        collection.directory: collection_assessments(collection)
        for collection in index.facts.collections
        if collection_in_scope(collection, Path(directory))
    }
    # keys: the prefix of an id tells its kind
    records = {**index.facts.facts, **index.findings, **index.checks}
    found = (
        assess_record(index, held, opinions[held[0].directory].get(one, []), today)
        for one, held in records.items()
        if held[0].directory in opinions
    )
    return tuple(r for r in found if r.group is not None)
