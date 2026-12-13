"""Split a scan entry into its evidence root and its glob."""

from __future__ import annotations

import re

_ROOTED = re.compile(r"([A-Za-z0-9_-]+):(.*)", re.DOTALL)


def split_scan_entry(entry: str) -> tuple[str | None, str]:
    """`(root, glob)` for `<root>:<glob>`, else `(None, entry)` for a glob under the checkout."""
    rooted = _ROOTED.fullmatch(entry)
    return (rooted.group(1), rooted.group(2)) if rooted else (None, entry)
