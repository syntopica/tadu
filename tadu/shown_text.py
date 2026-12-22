"""Make untrusted text safe to print."""

from __future__ import annotations

import unicodedata


def shown_text(text: str, limit: int = 300) -> str:
    """One line, without control, format or surrogate characters, at most `limit` characters."""
    kept = "".join(
        c for c in text if c.isspace() or unicodedata.category(c) not in ("Cc", "Cf", "Cs")
    )
    return " ".join(kept.split())[:limit]
