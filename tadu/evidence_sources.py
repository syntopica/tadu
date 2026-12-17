"""The files and folders a record names as evidence."""

from __future__ import annotations

from tadu.split_scan_entry import split_scan_entry


def evidence_sources(record: dict[str, object]) -> tuple[dict[str, object], ...]:
    """Each source of a fact that has a path, and each `evidence` entry of a check, as a source."""
    sources, entries = record.get("sources"), record.get("evidence")
    named = [split_scan_entry(str(e)) for e in entries] if isinstance(entries, list) else []
    return (
        *(
            s
            for s in (sources if isinstance(sources, list) else ())
            if isinstance(s, dict) and s.get("path")
        ),
        *({"root": root, "path": path} for root, path in named),
    )
