"""Check that a fact may supersede the fact it names."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_index import FactIndex


def supersede_problems(index: FactIndex, fact: dict[str, object]) -> tuple[str, ...]:
    """Problems named `supersedes`.

    The target must exist in the collection, share its subject and predicate, and be
    verified with no verified successor yet (a retraction may be superseded).
    """
    target = fact.get("supersedes")
    if target is None:
        return ()
    if not isinstance(target, str) or target not in index.facts:
        return (f"supersedes: no fact {target}",)
    old = index.facts[target][1]
    out = []
    if (old.get("subject"), old.get("predicate")) != (fact.get("subject"), fact.get("predicate")):
        out.append(f"supersedes: {target} has another subject or predicate")
    if old.get("state") != "verified" or index.successors.get(target):
        out.append(f"supersedes: {target} is not current")
    return tuple(out)
