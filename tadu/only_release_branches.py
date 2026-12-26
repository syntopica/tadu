"""Tell whether a push trigger is limited to release branches."""

from __future__ import annotations

import re

_BRANCHES = re.compile(r"(?s)\bbranches\s*:(.*?)(?=[\w-]+\s*:|\Z)")
_NAME = re.compile(r"[^\s,\[\]{}'\"]+")


def only_release_branches(push: str) -> bool:
    """True when every branch under `branches` is a release one, such as `release/1.2`.

    The backlog is committed to the working branch, so a push there does not start the workflow.
    """
    listed = _BRANCHES.search(push)
    names = [name for name in _NAME.findall(listed[1]) if name != "-"] if listed else []
    return bool(names) and all(re.match(r"releases?[/-]", name) for name in names)
