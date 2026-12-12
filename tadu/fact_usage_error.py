"""The error for a fact command that cannot be used as asked."""

from __future__ import annotations


class FactUsageError(Exception):
    """A bad option, an unknown fact or a directory that is no collection; the command exits 2."""
