"""One line of `fact list`."""

from __future__ import annotations

import json


def fact_line(fact_id: str, status: str, fact: dict[str, object]) -> str:
    """Id, status, topic/subject/predicate, value and date; `verified_by` and `[attested]` when so.

    `[attested]` marks a fact that rests on a source of kind `attestation`.
    """
    value = json.dumps(fact.get("value"), ensure_ascii=False)
    line = f"{fact_id} {status} {fact.get('topic')}/{fact.get('subject')}/{fact.get('predicate')}"
    line += f" value={value} as_of={fact.get('as_of')}"
    if fact.get("state") == "verified":
        line += f" verified_by={fact.get('verified_by')}"
    sources = fact.get("sources")
    kinds = (
        (s.get("kind") for s in sources if isinstance(s, dict)) if isinstance(sources, list) else ()
    )
    return f"{line} [attested]" if "attestation" in kinds else line
