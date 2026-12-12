"""Refuse the JSON constants NaN, Infinity and -Infinity."""

from __future__ import annotations

from tadu.strict_json_error import StrictJsonError


def strict_json_constant(name: str) -> object:
    """Raise StrictJsonError for the constant."""
    message = f"{name} is not allowed"
    raise StrictJsonError(message)
