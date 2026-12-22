"""Show a source and what a command does about it."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.shown_text import shown_text

if TYPE_CHECKING:
    from tadu.provider_item import ProviderItem

MAX_PARTS = 20


def print_source(
    source: str, item: ProviderItem, outcome: dict[str, object], *, as_json: bool
) -> None:
    """The source with its title and first parts; `outcome` follows, one line per key.

    Everything the provider said is printed through shown_text. JSON gives the source exactly,
    escaped, so a program can pass it back.
    """
    title = shown_text(item.title or "")
    parts = [shown_text(part) for part in item.parts[:MAX_PARTS]]
    left_out = len(item.parts) - len(parts)
    name = shown_text(source, 1100)
    if as_json:
        value = {"source": source, "state": item.state, "title": title, "parts": parts}
        print(json.dumps(value | {"parts_left_out": left_out} | outcome))
        return
    print(f"{name} ({item.state}): {title}")
    for part in parts:
        print(f"  - {part}")
    if left_out:
        print(f"  ({left_out} more parts left out)")
    for key, value_of in outcome.items():
        print(f"{key}: {value_of}")
