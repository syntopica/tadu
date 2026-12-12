"""Read a list of globs from a manifest."""

from __future__ import annotations

from tadu.valid_glob import valid_glob


def read_glob_list(raw: object, key: str, problems: list[str]) -> tuple[str, ...]:
    """The globs, or `()` with a problem for the list or for each invalid glob."""
    if not isinstance(raw, list):
        problems.append(f"{key}: must be a list of globs")
        return ()
    bad = [i for i, glob in enumerate(raw) if not (isinstance(glob, str) and valid_glob(glob))]
    problems.extend(f"{key}[{i}]: must be a relative glob without `..`" for i in bad)
    return () if bad else tuple(raw)
