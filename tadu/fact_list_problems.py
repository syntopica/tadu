"""Check the keys of a fact that hold a list of texts."""

from __future__ import annotations


def fact_list_problems(fact: dict[str, object]) -> tuple[str, ...]:
    """Problems named `notes` or `links`, with the index of a bad element."""
    out: list[str] = []
    for key in ("notes", "links"):
        items = fact.get(key, [])
        if not isinstance(items, list):
            out.append(f"{key}: must be a list of strings")
            continue
        out += [
            f"{key}[{i}]: must be a string" for i, t in enumerate(items) if not isinstance(t, str)
        ]
    return tuple(out)
