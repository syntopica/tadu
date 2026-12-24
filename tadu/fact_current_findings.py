"""Two current facts for one subject and predicate: V012."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding

if TYPE_CHECKING:
    from tadu.fact_file import FactFile
    from tadu.fact_index import FactIndex


def fact_current_findings(
    sound: tuple[tuple[FactFile, dict[str, object]], ...], index: FactIndex
) -> tuple[Finding, ...]:
    """V012 on each current fact that shares its subject and predicate with another."""
    groups: dict[tuple[str, str], dict[str, FactFile]] = {}
    for file, data in sound:
        if data.get("state") == "verified" and not index.successors.get(str(data.get("id"))):
            # as text: a file with a problem in one of them can hold a list
            key = (str(data.get("subject")), str(data.get("predicate")))
            groups.setdefault(key, {}).setdefault(str(data.get("id")), file)
    return tuple(
        Finding(
            "V012",
            "error",
            str(file.path),
            0,
            f"{len(files)} current facts for {subject} {predicate}",
        )
        for (subject, predicate), files in groups.items()
        if len(files) > 1
        for file in files.values()
    )
