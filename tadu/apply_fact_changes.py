"""Apply the texts `fact set` was given to a fact."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_required_keys import FACT_REQUIRED_KEYS
from tadu.fact_write_error import FactWriteError
from tadu.parse_fact_changes import parse_fact_changes

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def apply_fact_changes(
    collection: FactCollection, fact: dict[str, object], pairs: dict[str, str]
) -> dict[str, object]:
    """The fact with each key set; an empty text removes an optional key.

    FactWriteError for an empty text on a required key, or a text that does not parse.
    """
    cleared = [key for key, text in pairs.items() if text == ""]
    required = [
        f"{key}: required, cannot be cleared" for key in cleared if key in FACT_REQUIRED_KEYS
    ]
    if required:
        raise FactWriteError(tuple(required))
    given = {key: text for key, text in pairs.items() if key not in cleared}
    changed = {**fact, **parse_fact_changes(collection, fact, given)}
    return {key: value for key, value in changed.items() if key not in cleared}
