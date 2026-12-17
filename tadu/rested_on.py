"""The ids a finding rests on."""

from __future__ import annotations


def rested_on(finding: dict[str, object]) -> tuple[str, ...]:
    """Its facts, then its checks, in file order."""
    lists = (finding.get("facts"), finding.get("checks"))
    return tuple(str(i) for ids in lists if isinstance(ids, list) for i in ids)
