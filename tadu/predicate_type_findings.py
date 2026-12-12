"""K003: a predicate's type changed while verified facts use it."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.committed_predicate_type import committed_predicate_type
from tadu.finding import Finding

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection
    from tadu.verified_version import VerifiedVersion


def predicate_type_findings(
    top: Path, collection: FactCollection, first: dict[str, VerifiedVersion]
) -> tuple[Finding, ...]:
    """One K003 per predicate whose type now differs from its type where a verified fact first used it."""
    directory = collection.directory.relative_to(top).as_posix()
    found: dict[str, Finding] = {}
    for version in first.values():
        name = json.loads(version.normal_form).get("predicate")
        declared = collection.predicates.get(name) if isinstance(name, str) else None
        if declared is None or name in found:
            continue
        then = committed_predicate_type(top, version.commit, directory, name)
        if then is not None and then != declared.value_type:
            message = (
                f"predicate {name} was {then} when {version.fact_id} was verified in "
                f"{version.commit}, now {declared.value_type}; declare a new predicate"
            )
            # keys: guarded by `name in found`
            found[name] = Finding("K003", "error", str(collection.manifest), 0, message)
    return tuple(found.values())
