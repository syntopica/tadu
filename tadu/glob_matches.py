"""Match a POSIX path against a glob."""

from __future__ import annotations

import re


def glob_matches(path: str, pattern: str) -> bool:
    """Whether `path` matches `pattern`: `**` spans zero or more directories (`dir/**` all below).

    `*` and `?` never cross `/`; there are no `[...]` classes.
    """
    parts = pattern.split("/")
    last = len(parts) - 1
    regex = ""
    for index, part in enumerate(parts):
        if part == "**":
            regex += ".+" if index == last else "(?:[^/]+/)*"
        else:
            regex += re.escape(part).replace(r"\*", "[^/]*").replace(r"\?", "[^/]")
            regex += "" if index == last else "/"
    return re.fullmatch(regex, path) is not None
