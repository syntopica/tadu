"""A record as text that cannot imitate the rest of a brief."""

from __future__ import annotations

import json

# Characters that some readers show as a line break and JSON leaves as they are.
# keys: one per character
_BREAKS = {ord(c): f"\\u{ord(c):04x}" for c in "\x85\u2028\u2029"}


def brief_json(value: object) -> str:
    """A stored value as JSON: no line of it can be one of the brief's own."""
    return json.dumps(value, indent=2, ensure_ascii=False).translate(_BREAKS)
