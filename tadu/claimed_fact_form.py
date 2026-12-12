"""The normal form of a fact as it was claimed."""

from __future__ import annotations

from tadu.fact_normal_form import fact_normal_form

_ADDED = ("verified", "verified_by", "seal", "closed", "resolution")


def claimed_fact_form(fact: dict[str, object]) -> bytes:
    """Normal form of the fact as claimed: no transition keys, no recorded `checks`."""
    sources = fact.get("sources")
    plain = (
        [
            {k: v for k, v in s.items() if k != "checks"} if isinstance(s, dict) else s
            for s in sources
        ]
        if isinstance(sources, list)
        else sources
    )
    kept = {k: v for k, v in fact.items() if k not in _ADDED}
    return fact_normal_form(
        {**kept, "state": "claimed", **({} if plain is None else {"sources": plain})}
    )
