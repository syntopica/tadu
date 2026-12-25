"""Ask git whether it ignores a path."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.git_output import git_output

if TYPE_CHECKING:
    from pathlib import Path


def git_ignores(root: Path, path: str) -> bool:
    """True when an ignore rule covers `path`; False too where there is no git repository."""
    return git_output(root, "check-ignore", "--quiet", "--", path) is not None
