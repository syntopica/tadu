"""Print the keys of a record a reader wants to see."""

from __future__ import annotations


def print_record_lines(record: dict[str, object], keys: tuple[str, ...]) -> None:
    """`key: text` for each key it has, one line per item of a list. Text only: nothing is run."""
    for key in keys:
        value = record.get(key)
        for text in value if isinstance(value, list) else [value] if value is not None else []:
            print(f"{key}: {text}")
