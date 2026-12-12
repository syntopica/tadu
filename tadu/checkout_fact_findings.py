"""Every doctor finding for the fact collections of one git checkout."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.deleted_collection_findings import deleted_collection_findings
from tadu.fact_evidence_findings import fact_evidence_findings
from tadu.fact_file_findings import fact_file_findings
from tadu.fact_history_findings import fact_history_findings
from tadu.fact_manifest_findings import fact_manifest_findings
from tadu.fact_stale_findings import fact_stale_findings
from tadu.find_fact_manifests import find_fact_manifests
from tadu.read_fact_files import read_fact_files
from tadu.repository_collections import repository_collections
from tadu.sound_fact_files import sound_fact_files

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.finding import Finding


def checkout_fact_findings(top: Path, today: date) -> tuple[Finding, ...]:
    """Manifest, file, stale, evidence and history findings, sorted by path, line, then code."""
    found = list(fact_manifest_findings(top, find_fact_manifests(top)))
    collections, _ = repository_collections(top)
    index = build_fact_index(collections)
    live: set[str] = set()
    for collection in collections:
        files = read_fact_files(collection)
        sound = sound_fact_files(files, collection)
        found += fact_file_findings(collection, files, index, today)
        found += fact_stale_findings(sound, index, today)
        found += fact_evidence_findings(collection, sound)
        readable = sound_fact_files(files, collection, ("V001",))
        # keys: sound files hold unique ids (V004 names each file by its id)
        working = {str(data["id"]): data for _, data in sound if "id" in data}
        ids = {str(data["id"]) for _, data in readable if "id" in data}
        live |= ids
        newer = frozenset(ids - working.keys())
        found += fact_history_findings(top, collection, working, newer)
    found += deleted_collection_findings(top, frozenset(live))
    return tuple(sorted(found, key=lambda f: (f.path, f.line, f.code)))
