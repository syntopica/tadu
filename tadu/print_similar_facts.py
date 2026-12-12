"""List the facts that share a new fact's subject and predicate."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.fact_status import fact_status

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_collection import FactCollection


def print_similar_facts(collection: FactCollection, fact: dict[str, object], today: date) -> None:
    """One line per fact of any state with the same subject and predicate: id, status, value, date."""
    index = build_fact_index((collection,))
    for fact_id, (_, other) in sorted(index.facts.items()):
        if (other.get("subject"), other.get("predicate")) == (
            fact["subject"],
            fact["predicate"],
        ):
            value = json.dumps(other.get("value"), ensure_ascii=False)
            status = fact_status(index, fact_id, today)
            print(f"similar: {fact_id} {status} value={value} as_of={other.get('as_of')}")
