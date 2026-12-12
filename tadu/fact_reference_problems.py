"""Check the fact ids a fact holds: its own, `supersedes` and `related`."""

from __future__ import annotations

from tadu.is_fact_id import is_fact_id


def fact_reference_problems(fact: dict[str, object]) -> tuple[str, ...]:
    """Problems named `id`, `supersedes` or `related[i]`."""
    out = (
        ["id: must be f- and a lowercase UUID4"]
        if "id" in fact and not is_fact_id(fact["id"])
        else []
    )
    if "supersedes" in fact and not is_fact_id(fact["supersedes"]):
        out.append("supersedes: must be a fact id")
    related = fact.get("related", [])
    if not isinstance(related, list):
        return (*out, "related: must be a list of fact ids")
    out += [f"related[{i}]: must be a fact id" for i, r in enumerate(related) if not is_fact_id(r)]
    return tuple(out)
