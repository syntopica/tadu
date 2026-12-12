"""Type the texts `fact set` was given."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_list_keys import FACT_LIST_KEYS
from tadu.parse_collection_value import parse_collection_value
from tadu.parse_fact_list import parse_fact_list

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def parse_fact_changes(
    collection: FactCollection, fact: dict[str, object], pairs: dict[str, str]
) -> dict[str, object]:
    """The values by key: a value by its predicate (the new one, if also set), lists as lists."""
    out: dict[str, object] = {}
    for key, text in pairs.items():
        if key == "value":
            predicate = pairs.get("predicate", str(fact.get("predicate")))
            # keys: one entry per distinct key of `pairs`
            out[key] = parse_collection_value(collection, predicate, text)
        else:
            # keys: one entry per distinct key of `pairs`
            out[key] = parse_fact_list(key, text) if key in FACT_LIST_KEYS else text
    return out
