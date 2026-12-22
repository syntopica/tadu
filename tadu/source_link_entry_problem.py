"""Say why an entry of the links folder cannot be a link, before reading it."""

from __future__ import annotations


def source_link_entry_problem(mode: str, name: str) -> str | None:
    """The reason by its git mode and name; None for a regular `.json` file."""
    # git's output is decoded with U+FFFD for bytes that are not UTF-8
    if not name.isprintable() or "\ufffd" in name:
        return "its name is not plain UTF-8 text"
    if mode not in ("100644", "100755"):
        return "not a regular file"
    return None if name.endswith(".json") else "not a .json file"
