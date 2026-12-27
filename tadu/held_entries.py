"""Read a list a fact or a record holds before it is changed."""

from __future__ import annotations

from tadu.fact_write_error import FactWriteError


def held_entries(record: dict[str, object], key: str) -> list[object]:
    """The entries, none when the key is missing; FactWriteError when it holds anything else.

    Taking another value for an empty list would write the change over it.
    """
    value = record.get(key)
    if value is None:
        return []
    if not isinstance(value, list):
        msg = f"{key}: holds something other than a list, which this change would drop; correct the file first"
        raise FactWriteError((msg,))
    return value
