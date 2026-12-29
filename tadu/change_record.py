"""Apply the words of `finding set` or `check set` to a record."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.change_record_list import change_record_list
from tadu.fact_write_error import FactWriteError
from tadu.held_entries import held_entries
from tadu.parse_fact_list import parse_fact_list
from tadu.parse_record_change import parse_record_change

if TYPE_CHECKING:
    from collections.abc import Callable

    from tadu.record_kind import RecordKind


def change_record(
    record: dict[str, object],
    kind: RecordKind,
    words: list[str],
    resolve: Callable[[str, str], str],
) -> dict[str, object]:
    """The record with each word applied in turn; `key=` removes the key.

    `resolve(key, text)` gives the full id of a text that points at another record.
    """
    changed = dict(record)
    for word in words:
        key, sign, text = parse_record_change(word)
        if (key not in kind.keys and not key.startswith("x-")) or key in kind.managed:
            msg = f"{key}: cannot be set"
            raise FactWriteError((msg,))
        if key not in kind.lists and sign != "=":
            msg = f"{key}: holds one value, so only {key}=value works"
            raise FactWriteError((msg,))
        if not text and sign != "=":
            msg = f"{key}: {sign} needs a text; {key}= removes every entry"
            raise FactWriteError((msg,))
        if not text:
            changed.pop(key, None)
        elif key in kind.lists:
            texts = [str(t) for t in parse_fact_list(key, text)]
            full = texts if sign == "-=" else [resolve(key, t) for t in texts]
            items = [] if sign == "=" else held_entries(changed, key)
            # keys: a later word about the same key builds on the earlier one
            changed[key] = change_record_list(items, key, sign, full)
        else:
            # keys: a later word about the same key replaces the earlier one
            changed[key] = resolve(key, text)
    return changed
