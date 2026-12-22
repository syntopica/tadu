"""Say whether an invalid link file may be about a source that is to be completed."""

from __future__ import annotations


def invalid_may_hold(source: str, now: dict[str, str | None], first: dict[str, str | None]) -> bool:
    """`now` and `first` are invalid_link_sources of this read and of the run's first one.

    A file that names the source holds it; one whose source cannot be read holds it when it
    appeared during the run, so that one broken file does not stop every other source.
    """
    return any(
        named == source or (named is None and entry not in first) for entry, named in now.items()
    )
