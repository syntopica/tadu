"""Load a fact collection's manifest."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_collection import FactCollection
from tadu.fact_collection_error import FactCollectionError
from tadu.fact_manifest_keys import FACT_MANIFEST_KEYS
from tadu.fact_manifest_version import fact_manifest_version
from tadu.read_evidence_roots import read_evidence_roots
from tadu.read_fact_manifest import read_fact_manifest
from tadu.read_fact_predicate import read_fact_predicate
from tadu.read_glob_list import read_glob_list
from tadu.read_person_rules import read_person_rules
from tadu.read_persons import read_persons
from tadu.read_positive_int import read_positive_int
from tadu.read_scan_roots import read_scan_roots
from tadu.read_string_map import read_string_map
from tadu.signed_in_login import SIGNED_IN_LOGIN

if TYPE_CHECKING:
    from pathlib import Path

_STALE_DAYS = 14


def load_fact_collection(manifest: Path) -> FactCollection:
    """The collection declared by `manifest`.

    FactCollectionError with one problem per defect, each starting with its key;
    NewerFormatError when `tadu` is above 2.
    For a signed-in person it has no evidence roots: a manifest names any directory of the server.
    """
    problems: list[str] = []
    raw = read_fact_manifest(manifest)
    version = fact_manifest_version(manifest, raw, problems)
    if raw.get("record") != "fact":
        problems.append('record: must be "fact"' if "record" in raw else "record: required")
    problems.extend(
        f"{k}: unknown key" for k in raw if k not in FACT_MANIFEST_KEYS and not k.startswith("x-")
    )
    # path-name: the default display name is the collection folder's name
    name = raw.get("name", manifest.parent.name)
    if not isinstance(name, str):
        problems.append("name: must be a string")
    topics = read_string_map(raw["topics"], "topics", problems) if "topics" in raw else {}
    problems.extend(f"{k}: required" for k in ("topics", "predicates") if k not in raw)
    declared = raw.get("predicates", {})
    if not isinstance(declared, dict):
        problems.append("predicates: must be an object")
        declared = {}
    predicates = {n: read_fact_predicate(p, n, problems) for n, p in declared.items()}
    stale = read_positive_int(
        raw.get("claimed_stale_after_days", _STALE_DAYS), "claimed_stale_after_days", problems
    )
    strings = read_string_map(raw.get("evidence_roots", {}), "evidence_roots", problems)
    roots = read_evidence_roots(strings, problems)
    scan = read_glob_list(raw.get("scan", []), "scan", problems)
    exclude = read_glob_list(raw.get("scan_exclude", []), "scan_exclude", problems)
    read_scan_roots(scan, "scan", roots, problems)
    read_scan_roots(exclude, "scan_exclude", roots, problems)
    persons = read_persons(raw.get("persons", {}), problems)
    rules = read_person_rules(raw.get("person_rules", []), persons, problems)
    if problems:
        raise FactCollectionError(manifest, tuple(problems))
    return FactCollection(
        manifest.parent,
        manifest,
        version,
        str(name),
        topics,
        {n: p for n, p in predicates.items() if p is not None},
        stale or _STALE_DAYS,
        roots if SIGNED_IN_LOGIN.get() is None else {},
        scan,
        exclude,
        persons,
        rules,
    )
