"""Raised when JSON text breaks the strict rules a fact file keeps."""

from __future__ import annotations


class StrictJsonError(ValueError):
    """Duplicate keys, NaN, Infinity or a float in a fact file."""
