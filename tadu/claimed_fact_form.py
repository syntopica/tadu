"""The normal form of a fact as it was claimed."""

from __future__ import annotations

import json

from tadu.canonical_fact_text import canonical_fact_text
from tadu.fact_normal_form import fact_normal_form

_ADDED = ("verified", "verified_by", "seal", "closed", "resolution")


def claimed_fact_form(fact: dict[str, object]) -> bytes:
    """Normal form of the fact as claimed: no transition keys, no recorded `checks`.

    Without the empty values a write leaves out, so a claim that holds some equals its closed copy.
    """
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
    claimed = {**kept, "state": "claimed", **({} if plain is None else {"sources": plain})}
    return fact_normal_form(json.loads(canonical_fact_text(claimed)))
