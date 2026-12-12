"""Parse the bytes of a git tree object."""

from __future__ import annotations


def git_tree_entries(data: bytes, width: int) -> tuple[tuple[str, str, str], ...]:
    """Each entry as (mode, name, object id), the id `width` bytes long in the tree."""
    out, at = [], 0
    while at < len(data):
        space = data.index(b" ", at)
        nul = data.index(b"\0", space)
        name = data[space + 1 : nul].decode(errors="replace")
        out.append((data[at:space].decode(), name, data[nul + 1 : nul + 1 + width].hex()))
        at = nul + 1 + width
    return tuple(out)
