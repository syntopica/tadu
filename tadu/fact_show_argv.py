"""The command line of one `fact_show` call."""

from __future__ import annotations


def fact_show_argv(arguments: dict[object, object]) -> list[str] | str:
    """`fact show ID`, or a sentence saying what is wrong with the arguments."""
    fact_id = arguments.get("id")
    if set(arguments) != {"id"} or not isinstance(fact_id, str) or not fact_id.strip():
        return "fact_show takes one string argument: id"
    if fact_id.startswith("-"):
        return "id must not start with -"
    return ["fact", "show", fact_id]
