"""Leave out the variables that point git at another repository."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

LOCATION = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_PREFIX")


def without_git_location(environment: Mapping[str, str]) -> dict[str, str]:
    """The environment without them: git sets them for its hooks, and tadu names the folder it means."""
    return {name: value for name, value in environment.items() if name not in LOCATION}
