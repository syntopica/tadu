"""The environment of every git command tadu reads an answer from."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from tadu.without_git_location import without_git_location

if TYPE_CHECKING:
    from collections.abc import Mapping

# a partial clone fetches what it lacks while git reads: a server that sends nothing for a minute
# ends the command (HTTP only; ssh has its own ServerAliveInterval)
_STALLED = {"GIT_HTTP_LOW_SPEED_LIMIT": "1", "GIT_HTTP_LOW_SPEED_TIME": "60"}
# whatever the user's shell sets: messages in English, tadu's own pathspec signs read as such, and
# commits as they were made (`git replace` changes the history under the same HEAD)
_FIXED = {
    "LC_ALL": "C",
    "GIT_NO_REPLACE_OBJECTS": "1",
    "GIT_LITERAL_PATHSPECS": "0",
    "GIT_GLOB_PATHSPECS": "0",
    "GIT_NOGLOB_PATHSPECS": "0",
    "GIT_ICASE_PATHSPECS": "0",
}
# nobody can answer: no question on the terminal and no window from an askpass program
_SILENT = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "", "SSH_ASKPASS_REQUIRE": "never"}


def git_environment(added: Mapping[str, str] | None = None, *, silent: bool) -> dict[str, str]:
    """This process's environment with `added`, and what no setting of the user may change.

    `silent` when nobody can answer git: it then fails instead of asking for a password.
    """
    kept = {**_STALLED, **without_git_location(os.environ), **(added or {}), **_FIXED}
    return kept | _SILENT if silent else kept
