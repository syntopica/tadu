"""Read one predicate of a manifest."""

from __future__ import annotations

from tadu.fact_predicate import FactPredicate
from tadu.fact_value_types import FACT_VALUE_TYPES
from tadu.read_positive_int import read_positive_int

_KEYS = ("value", "values", "stale_after_days")


def read_fact_predicate(raw: object, name: str, problems: list[str]) -> FactPredicate | None:
    """The predicate `name`, or None with problems named `predicates.<name>.<key>`."""
    key = f"predicates.{name}"
    if not isinstance(raw, dict):
        problems.append(f"{key}: must be an object")
        return None
    before = len(problems)
    problems.extend(
        f"{key}.{k}: unknown key" for k in raw if k not in _KEYS and not str(k).startswith("x-")
    )
    value_type = raw.get("value")
    if value_type not in FACT_VALUE_TYPES:
        problems.append(f"{key}.value: must be one of {', '.join(FACT_VALUE_TYPES)}")
    values = raw.get("values", [])
    if value_type == "enum" and not (
        isinstance(values, list) and values and all(isinstance(v, str) for v in values)
    ):
        problems.append(f"{key}.values: required for enum, a list of strings")
    stale = raw.get("stale_after_days")
    if "stale_after_days" in raw:
        stale = read_positive_int(stale, f"{key}.stale_after_days", problems)
    if len(problems) > before:
        return None
    return FactPredicate(str(value_type), tuple(values) if value_type == "enum" else (), stale)
