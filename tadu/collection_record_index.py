"""Index the records a command on one collection can refer to."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_checkout import fact_checkout
from tadu.repository_record_index import repository_record_index

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def collection_record_index(collection: FactCollection) -> RecordIndex:
    """Every record of the checkout that holds `collection`."""
    return repository_record_index(fact_checkout(collection.directory))
