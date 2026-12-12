"""Check every source of a fact, and the document `checks` a verified fact needs."""

from __future__ import annotations

from tadu.source_problems import source_problems


def fact_sources_problems(fact: dict[str, object]) -> tuple[str, ...]:
    """Problems named `sources[i].<key>`."""
    sources = fact.get("sources", [])
    if not isinstance(sources, list):
        return ("sources: must be a list",)
    out: list[str] = []
    for i, source in enumerate(sources):
        if not isinstance(source, dict):
            out.append(f"sources[{i}]: must be an object")
            continue
        out += [f"sources[{i}].{p}" for p in source_problems(source)]
        if (
            fact.get("state") == "verified"
            and source.get("kind") == "document"
            and "checks" not in source
        ):
            out.append(f"sources[{i}].checks: required on a verified document")
    return tuple(out)
