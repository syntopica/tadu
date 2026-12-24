"""Put a source among those a fact has."""

from __future__ import annotations

from tadu.fact_usage_error import FactUsageError


def placed_source(sources: list[object], source: object, index: int | None) -> list[object]:
    """The sources with the new one last, or in the place of number `index`, counted from 0.

    FactUsageError when the fact has no source of that number.
    """
    if index is None:
        return [*sources, source]
    if not 0 <= index < len(sources):
        msg = f"--replace {index}: the fact has {len(sources)} sources, numbered from 0"
        raise FactUsageError(msg)
    return [*sources[:index], source, *sources[index + 1 :]]
