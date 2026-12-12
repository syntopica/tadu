"""Citation and tripwire findings over the scanned documents."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.checkout_document_path import checkout_document_path
from tadu.document_citation_findings import document_citation_findings
from tadu.document_tripwire_findings import document_tripwire_findings
from tadu.fact_tripwires import fact_tripwires
from tadu.find_citations import find_citations
from tadu.finding import Finding
from tadu.is_frozen_document import is_frozen_document
from tadu.scanned_documents import scanned_documents

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.fact_index import FactIndex

_MAX_BYTES = 2_000_000


def fact_document_findings(top: Path, index: FactIndex, today: date) -> tuple[Finding, ...]:
    """D001 to D006 for every file some collection scans, each file read once.

    A frozen file is skipped whole. Citations resolve against every collection; a tripwire fires
    only for a fact of a collection that scans the file.
    """
    owners: dict[Path, list[int]] = {}
    for number, collection in enumerate(index.collections):
        for name in scanned_documents(top, collection):
            owners.setdefault(name, []).append(number)
    wires = [fact_tripwires(index, c, today) for c in index.collections]
    found: list[Finding] = []
    for name, numbers in owners.items():
        path = checkout_document_path(top, name)
        if path is None or is_frozen_document(path):
            continue
        shown = str(path)
        try:
            if path.stat().st_size > _MAX_BYTES:
                found.append(Finding("D006", "warning", shown, 0, "larger than 2 MB, skipped"))
                continue
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            found.append(Finding("D006", "warning", shown, 0, "not UTF-8 text, skipped"))
            continue
        except OSError:
            continue
        found += document_citation_findings(index, shown, find_citations(text), today)
        active = tuple(w for n in numbers for w in wires[n])
        found += document_tripwire_findings(index, shown, text, active)
    return tuple(sorted(found, key=lambda f: (f.path, f.line, f.code)))
