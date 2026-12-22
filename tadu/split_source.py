"""Read a source, `PROVIDER:ID`."""

from __future__ import annotations

import unicodedata

from tadu.provider_error import ProviderError
from tadu.provider_name_pattern import PROVIDER_NAME_PATTERN
from tadu.shown_text import shown_text


def split_source(source: str) -> tuple[str, str]:
    """The provider's name and its ID for the item, split at the first `:`."""
    name, _, source_id = source.partition(":")
    if (
        not PROVIDER_NAME_PATTERN.fullmatch(name)
        or len(source_id) not in range(1, 1001)
        or any(unicodedata.category(c) in ("Cc", "Cs") for c in source_id)
    ):
        msg = shown_text(f"not a source, PROVIDER:ID: {source}")
        raise ProviderError(msg)
    return name, source_id
