"""Keep two categories apart when their names make the same slug."""

from __future__ import annotations

import itertools
import re


def distinct_categories(
    found: list[tuple[dict[str, object], str | None, bool]],
) -> list[tuple[dict[str, object], str | None, bool]]:
    """The converted tasks, the second name of a slug getting it with a number: `c` and `c-2`.

    `C#` and `C++` are two categories; `Bug fixes` and `bug-fixes` are one written two ways.
    """
    names: dict[str, str] = {}
    kept: list[tuple[dict[str, object], str | None, bool]] = []
    for task, shown, loose in found:
        if shown is not None:
            slug = str(task["category"])
            name = re.sub(r"[\s_-]+", " ", shown).strip().casefold()
            tried = itertools.chain([slug], (f"{slug}-{n}" for n in itertools.count(2)))
            # keys: the first name of each slug is the one that keeps it
            free = next(each for each in tried if names.setdefault(each, name) == name)
            kept.append(({**task, "category": free}, shown, loose))
        else:
            kept.append((task, shown, loose))
    return kept
