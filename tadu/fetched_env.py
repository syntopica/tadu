"""The environment git reads fetched commits in."""

from __future__ import annotations

# `git replace` can put another tree under a fetched commit id; in a partial clone git would
# fetch what it lacks, for as long as that takes and asking for a password. A git older than
# 2.45 still fetches, but never asks.
FETCHED_ENV = {
    "GIT_NO_REPLACE_OBJECTS": "1",
    "GIT_NO_LAZY_FETCH": "1",
    "GIT_TERMINAL_PROMPT": "0",
}
