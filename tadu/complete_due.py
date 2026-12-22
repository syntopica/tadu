"""Complete the source of a link that was just found due."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.complete_source import complete_source
from tadu.may_complete import may_complete
from tadu.provider_error import ProviderError
from tadu.settle_row import SettleRow
from tadu.split_source import split_source

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.provider import Provider
    from tadu.source_link import SourceLink


def complete_due(directory: Path, link: SourceLink, providers: dict[str, Provider]) -> SettleRow:
    """The provider is given the link's revision and refuses one that is no longer current."""
    name, source_id = split_source(link.source)
    # the config is read again during a run: the provider may be gone by now
    provider = providers.get(name)
    if provider is None or not may_complete(provider, directory):
        return SettleRow(
            "due", person=True, detail="this workspace is not in `auto` for its provider"
        )
    try:
        result, reason = complete_source(provider, source_id, link.revision)
    # anything that goes wrong once the program may have run leaves the outcome open
    except (ProviderError, OSError, RuntimeError) as error:
        return SettleRow("outcome_unknown", person=True, detail=f"{error}; the next run will tell")
    known = {
        "completed": SettleRow("completed", person=False, detail=""),
        "changed": SettleRow(
            "held", person=True, detail="the source changed while it was being completed"
        ),
    }
    return known.get(result) or SettleRow("refused", person=True, detail=str(reason))
