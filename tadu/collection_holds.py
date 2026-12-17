"""Whether a collection holds a record."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.indexed_record import indexed_record
from tadu.stored_record_paths import stored_record_paths

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def collection_holds(index: RecordIndex, collection: FactCollection, record_id: str) -> bool:
    """True also for one that cannot be read, which doctor reports by itself."""
    found = indexed_record(index, record_id)
    if found is not None and found[0].directory == collection.directory:
        return True
    return bool(stored_record_paths(collection, record_id))
