"""Refuse a JSON number written as a float."""

from __future__ import annotations

from tadu.strict_json_error import StrictJsonError


def strict_json_float(text: str) -> object:
    """Raise StrictJsonError for the float."""
    message = f"float {text} is not allowed; use a decimal string"
    raise StrictJsonError(message)
