"""Tell whether a GitHub Actions workflow starts on a push that changes only the backlog."""

from __future__ import annotations

import re

from tadu.only_release_branches import only_release_branches
from tadu.push_trigger import push_trigger

_BACKLOG = re.compile(r"\.tadu\b|backlog")
_ONLY_SOME_PATHS = re.compile(r"\bpaths\s*:")
_TAGS = re.compile(r"\btags(?:-ignore)?\s*:")
_BRANCHES = re.compile(r"\bbranches(?:-ignore)?\s*:")


def runs_on_every_push(workflow: str) -> bool:
    """True when a push to a branch starts the workflow and nothing in it mentions the backlog.

    A workflow that names `.tadu` or a backlog outside a comment excludes it or classifies the
    change in a job; one with `paths` runs only for the files it lists, one with `tags` alone
    only for tags, and one limited to release branches never for a backlog commit.
    """
    # shortcut: reads the text, not YAML; parse it if a real workflow is ever judged wrongly
    text = re.sub(r"(?m)(^|\s)#.*$", "", workflow)
    push = push_trigger(text)
    if push is None or _BACKLOG.search(text) or _ONLY_SOME_PATHS.search(push):
        return False
    if only_release_branches(push):
        return False
    return not _TAGS.search(push) or bool(_BRANCHES.search(push))
