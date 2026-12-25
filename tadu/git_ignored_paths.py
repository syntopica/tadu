"""Ask git which of many paths it ignores."""

from __future__ import annotations

import os
import subprocess
from typing import TYPE_CHECKING

from tadu.without_git_location import without_git_location

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


def git_ignored_paths(root: Path, paths: Iterable[str]) -> frozenset[str]:
    """Those of `paths` an ignore rule covers; empty where there is no git repository.

    A tracked file is not ignored, whatever the rules say.
    """
    try:
        done = subprocess.run(  # noqa: S603 - git from PATH, fixed arguments, paths on stdin
            ["git", "-C", str(root), "check-ignore", "--stdin", "-z"],  # noqa: S607
            input=b"".join(os.fsencode(path) + b"\0" for path in paths),
            capture_output=True,
            env=without_git_location(os.environ),
            check=False,
        )
    except OSError:
        return frozenset()
    return frozenset(os.fsdecode(path) for path in done.stdout.split(b"\0") if path)
