"""The form in which quotes and documents are compared."""

from __future__ import annotations

import unicodedata


def normalise_for_quote(text: str) -> str:
    """NFKC, case-folded, every whitespace run one space, stripped."""
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())
