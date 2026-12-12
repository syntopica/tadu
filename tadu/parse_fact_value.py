"""Parse a fact value typed on the command line."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_number_pattern import FACT_NUMBER_PATTERN
from tadu.is_fact_date import is_fact_date
from tadu.parse_fact_money import parse_fact_money

if TYPE_CHECKING:
    from tadu.fact_predicate import FactPredicate


def parse_fact_value(text: str, predicate: FactPredicate) -> object:
    """The typed value for `text`; ValueError names the expected form."""
    kind = predicate.value_type
    if text == "null":
        return None
    if kind == "money":
        return parse_fact_money(text)
    ok = {
        "bool": text in ("true", "false"),
        "date": is_fact_date(text),
        "number": FACT_NUMBER_PATTERN.fullmatch(text) is not None,
        "text": True,
        "enum": text in predicate.values,
    }[kind]
    if not ok:
        expected = {
            "bool": "true or false",
            "date": "a real day, YYYY-MM-DD",
            "number": "a decimal such as -12.5",
            "enum": f"one of {', '.join(predicate.values)}",
        }[kind]
        msg = f"{kind} must be {expected}, not {text!r}"
        raise ValueError(msg)
    return text == "true" if kind == "bool" else text
