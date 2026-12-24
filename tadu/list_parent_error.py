"""The error for a --parent that names no one task."""

from __future__ import annotations


class ListParentError(Exception):
    """`tadu list --parent` got a key that is too short, names no task or names several."""
