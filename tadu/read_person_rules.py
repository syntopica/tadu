"""Read the person rules of a manifest."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from tadu.has_nested_quantifier import has_nested_quantifier
from tadu.person_rule import PersonRule

if TYPE_CHECKING:
    from collections.abc import Container


def read_person_rules(
    raw: object, persons: Container[str], problems: list[str]
) -> tuple[PersonRule, ...]:
    """Each `{"match": pattern, "persons": [slug, ...]}`; a bad one is a problem and left out."""
    if not isinstance(raw, list):
        problems.append("person_rules: must be a list")
        return ()
    rules = []
    for number, item in enumerate(raw):
        key = f"person_rules[{number}]"
        match, named = (
            (item.get("match"), item.get("persons")) if isinstance(item, dict) else ("", [])
        )
        if not (isinstance(item, dict) and set(item) == {"match", "persons"}):
            problems.append(f"{key}: must be an object with match and persons")
        elif not isinstance(match, str) or not isinstance(named, list) or not named:
            problems.append(f"{key}: needs a pattern and a non-empty list of persons")
        elif unknown := [p for p in named if not isinstance(p, str) or p not in persons]:
            problems.append(f"{key}: {unknown[0]} is not declared in persons")
        else:
            try:
                if has_nested_quantifier(match):
                    problems.append(
                        f"{key}: a repeated group can match a text in several ways and can hang"
                    )
                    continue
                rules.append(PersonRule(re.compile(match), tuple(named)))
            except (re.error, OverflowError) as error:
                problems.append(f"{key}: {error}")
    return tuple(rules)
