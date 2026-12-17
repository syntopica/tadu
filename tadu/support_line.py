"""One line about a fact or check under a finding."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.record_index import RecordIndex
    from tadu.support import Support


def support_line(support: Support, index: RecordIndex) -> str:
    """Its id, what it is and says now, and what happened to it; a successor's value follows."""
    if support.state == "unknown":
        return f"{support.id}: {support.message}"
    if support.id in index.checks:
        check = index.checks[support.id][1]
        said = f"{check['subject']} {check['status']} {check.get('checked', '')}".rstrip()
        return f"{support.id} {said}: {support.message}"
    facts = index.facts.facts
    fact = facts[support.id][1]
    value = json.dumps(fact.get("value"), ensure_ascii=False)
    line = f"{support.id} {fact.get('subject')}/{fact.get('predicate')} {fact.get('state')} value={value}: {support.message}"
    if support.successor is None:
        return line
    after = json.dumps(facts[support.successor][1].get("value"), ensure_ascii=False)
    return f"{line} value={after}"
