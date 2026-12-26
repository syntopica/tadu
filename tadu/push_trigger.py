"""Find the push trigger in the text of a GitHub Actions workflow."""

from __future__ import annotations

import re

_ON = re.compile(r"""(?m)^(?:on|"on"|'on')\s*:(.*(?:\n(?:[ \t-].*)?)*)""")
_PUSH_KEY = re.compile(r"(?m)^([ \t]+)push\s*:(.*(?:\n(?:\1[ \t]+.*|[ \t]*))*)")
_PUSH_NAME = re.compile(r"(?<![\w-])push(?![\w-])")


def push_trigger(workflow: str) -> str | None:
    """The settings under `push`, empty when it has none, or None when a push starts nothing."""
    on = _ON.search(workflow)
    if on is None:
        return None
    key = _PUSH_KEY.search(on[1])
    if key is not None:
        return key[2]
    # `on: push`, `on: [push, ...]`, a list, or a flow mapping, whose settings are all on it
    return on[1] if _PUSH_NAME.search(on[1]) else None
