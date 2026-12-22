"""Check one item of a provider's answer."""

from __future__ import annotations

from tadu.provider_error import ProviderError
from tadu.provider_item import ProviderItem


def parse_provider_item(name: str, value: object) -> ProviderItem:
    """ProviderError, naming the provider `name`, for an item that does not fit."""
    fields = value if isinstance(value, dict) else {}
    source_id, state = fields.get("id"), fields.get("state")
    revision, title = fields.get("revision"), fields.get("title")
    parts = fields.get("parts", [])
    present = state in ("open", "completed")
    if not isinstance(source_id, str) or not (present or state in ("missing", "unknown")):
        problem = "an item without a valid id and state"
    elif (present or revision is not None) and not (
        isinstance(revision, str) and len(revision) in range(1, 201)
    ):
        problem = "an item without a valid revision"
    elif not (title is None or isinstance(title, str)):
        problem = "a title that is not text"
    elif not isinstance(parts, list) or not all(isinstance(part, str) for part in parts):
        problem = "parts that are not a list of texts"
    else:
        return ProviderItem(source_id, str(state), revision, title, tuple(parts))
    msg = f"provider {name}: {problem}"
    raise ProviderError(msg)
