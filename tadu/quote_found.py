"""Whether a quote appears in a text."""

from __future__ import annotations

from tadu.normalise_for_quote import normalise_for_quote


def quote_found(text: str, quote: str) -> bool:
    """Normalised substring search."""
    return normalise_for_quote(quote) in normalise_for_quote(text)
