"""Parse a value typed for a predicate of a collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_write_error import FactWriteError
from tadu.parse_fact_value import parse_fact_value

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def parse_collection_value(collection: FactCollection, predicate: str, text: str) -> object:
    """The typed value; FactWriteError for an undeclared predicate or a value of the wrong type."""
    declared = collection.predicates.get(predicate)
    if declared is None:
        msg = f"predicate: {predicate} is not declared in the collection"
        raise FactWriteError((msg,))
    try:
        return parse_fact_value(text, declared)
    except ValueError as error:
        raise FactWriteError((f"value: {error}",)) from error
