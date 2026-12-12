"""Find the JSON floats in a fact."""

from __future__ import annotations


def fact_float_paths(value: object, path: str = "") -> tuple[str, ...]:
    """The key path of every float inside `value`; the format holds none (numbers are strings)."""
    if isinstance(value, float):
        return (path or "value",)
    if isinstance(value, dict):
        return tuple(
            p for k, v in value.items() for p in fact_float_paths(v, f"{path}.{k}".lstrip("."))
        )
    if isinstance(value, list):
        return tuple(p for i, v in enumerate(value) for p in fact_float_paths(v, f"{path}[{i}]"))
    return ()
