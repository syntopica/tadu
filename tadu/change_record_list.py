"""Change one list of a record."""

from __future__ import annotations

from tadu.fact_write_error import FactWriteError


def change_record_list(items: list[object], key: str, sign: str, texts: list[str]) -> list[object]:
    """The list replaced (`=`), with the texts added once (`+=`), or without them (`-=`).

    `-=` takes a whole item or the beginning of exactly one; FactWriteError otherwise.
    """
    if sign == "=":
        return list(texts)
    if sign == "+=":
        return [*items, *(t for t in texts if t not in items)]
    left = list(items)
    for text in texts:
        begins = [i for i in left if str(i).startswith(text)]
        hits = [text] if text in left else begins
        if len(hits) != 1:
            msg = f"{key}: {text!r} names {len(hits)} of its items, not one"
            raise FactWriteError((msg,))
        left.remove(hits[0])
    return left
