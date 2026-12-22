"""The error of a source link."""

from __future__ import annotations


class SourceLinkError(ValueError):
    """A link file that is not fully valid, or two active links for one source."""
