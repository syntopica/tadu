"""Read an object of strings from a manifest."""

from __future__ import annotations


def read_string_map(raw: object, key: str, problems: list[str]) -> dict[str, str]:
    """The map, or `{}` with a problem for each value that is not a string."""
    if not isinstance(raw, dict):
        problems.append(f"{key}: must be an object")
        return {}
    bad = [name for name, value in raw.items() if not isinstance(value, str)]
    problems.extend(f"{key}.{name}: must be a string" for name in bad)
    return {} if bad else dict(raw)
