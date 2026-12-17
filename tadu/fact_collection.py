"""A fact collection as its manifest declares it."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_predicate import FactPredicate
    from tadu.person_rule import PersonRule


@dataclass(frozen=True)
class FactCollection:
    """The manifest's directory and path, and every setting read from it."""

    directory: Path
    manifest: Path
    version: int
    name: str
    topics: dict[str, str]
    predicates: dict[str, FactPredicate]
    claimed_stale_after_days: int
    evidence_roots: dict[str, Path]
    scan: tuple[str, ...]
    scan_exclude: tuple[str, ...]
    persons: dict[str, str] = field(default_factory=dict)
    person_rules: tuple[PersonRule, ...] = ()
