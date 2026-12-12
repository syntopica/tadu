"""Check a stored fact value against its predicate."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_number_pattern import FACT_NUMBER_PATTERN
from tadu.is_fact_date import is_fact_date
from tadu.is_fact_money import is_fact_money

if TYPE_CHECKING:
    from tadu.fact_predicate import FactPredicate


def fact_value_problem(value: object, predicate: FactPredicate) -> str | None:
    """A problem named `value`, or None. A `null` value is judged elsewhere."""
    kind = predicate.value_type
    if value is None:
        return None
    ok = {
        "bool": isinstance(value, bool),
        "date": is_fact_date(value),
        "money": is_fact_money(value),
        "number": isinstance(value, str) and FACT_NUMBER_PATTERN.fullmatch(value) is not None,
        "text": isinstance(value, str),
        "enum": isinstance(value, str) and value in predicate.values,
    }[kind]
    if ok:
        return None
    return f"value: must be of type {kind}" + (
        f" ({', '.join(predicate.values)})" if kind == "enum" else ""
    )
