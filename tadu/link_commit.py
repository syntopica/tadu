"""Make the commit that writes one link, without touching the checkout."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.fetched_env import FETCHED_ENV
from tadu.run_git import run_git
from tadu.source_link_folder import SOURCE_LINK_FOLDER
from tadu.source_link_text import source_link_text

if TYPE_CHECKING:
    from tadu.remote_tip import RemoteTip
    from tadu.source_link import SourceLink


def link_commit(tip: RemoteTip, link: SourceLink, message: str) -> str:
    """The id of a commit on top of `tip` that changes the link's file only; nothing is pushed.

    `tip` is the workspace's, `place` its folder. HistoryError when git fails.
    """
    path = f"{tip.place}{SOURCE_LINK_FOLDER}/{link.name}"
    write = ("hash-object", "-w", "--stdin")
    blob = run_git(tip.root, write, source_link_text(link), env=FETCHED_ENV).strip()
    # writes: a temporary index in a directory of its own, removed on leaving
    with tempfile.TemporaryDirectory() as scratch:
        # an index of its own: the person's staged changes stay where they are
        env = {**FETCHED_ENV, "GIT_INDEX_FILE": str(Path(scratch) / "index")}
        run_git(tip.root, ("read-tree", tip.commit), env=env)
        entry = f"100644 {blob}\t{path}\0"
        run_git(tip.root, ("update-index", "-z", "--index-info"), entry, env=env)
        tree = run_git(tip.root, ("write-tree",), env=env).strip()
    commit = ("commit-tree", tree, "-p", tip.commit)
    return run_git(tip.root, commit, f"{message}\n", env=FETCHED_ENV).strip()
