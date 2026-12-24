"""Build a JSON object from its pairs, refusing a repeated key.

Python keeps the last of two equal keys, so what the first one held would be lost.
"""

from __future__ import annotations

from tadu.strict_json_error import StrictJsonError


def strict_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Return the pairs as a dict, or raise StrictJsonError on a repeated key."""
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            message = f"duplicate key {key!r}"
            raise StrictJsonError(message)
        # keys: a repeated key raised above
        result[key] = value
    return result
