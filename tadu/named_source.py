"""Read only the `source` of a file that is not a valid link."""

from __future__ import annotations

from tadu.parse_strict_json import parse_strict_json
from tadu.provider_error import ProviderError
from tadu.split_source import split_source


def named_source(content: bytes) -> str | None:
    """The source it names; None unless that can be said without any doubt."""
    try:
        data = parse_strict_json(content.decode())
        source = data.get("source") if isinstance(data, dict) else None
        if not isinstance(source, str):
            return None
        split_source(source)
    except (ValueError, RecursionError, ProviderError):
        return None
    return source
