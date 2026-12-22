"""Ask a provider to complete one source."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.provider_answer import provider_answer
from tadu.provider_error import ProviderError
from tadu.shown_text import shown_text

if TYPE_CHECKING:
    from tadu.provider import Provider


def complete_source(provider: Provider, source_id: str, revision: str) -> tuple[str, str | None]:
    """`completed`, `changed` or `refused` with its reason; ProviderError: the outcome is unknown."""
    request: dict[str, object] = {
        "protocol": 1,
        "operation": "complete",
        "id": source_id,
        "revision": revision,
    }
    answer = provider_answer(provider, request)
    result, reason = answer.get("result"), answer.get("reason")
    if result in ("completed", "changed"):
        return str(result), None
    shown = shown_text(reason) if isinstance(reason, str) else ""
    if result != "refused" or not shown:
        msg = f"provider {provider.name}: no result, or a refusal without a reason"
        raise ProviderError(msg)
    return "refused", shown
