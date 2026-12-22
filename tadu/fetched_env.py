"""The environment of every read of a fetched commit."""

from __future__ import annotations

# `git replace` can put another tree under a fetched commit id
FETCHED_ENV = {"GIT_NO_REPLACE_OBJECTS": "1"}
