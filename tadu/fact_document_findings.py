"""Citation and tripwire findings over the scanned documents."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.allowed_citations import allowed_citations
from tadu.checkout_document_path import checkout_document_path
from tadu.document_citation_findings import document_citation_findings
from tadu.document_tripwire_findings import document_tripwire_findings
from tadu.fact_document_size_cap import MAX_DOCUMENT_BYTES
from tadu.fact_tripwires import fact_tripwires
from tadu.find_citations import find_citations
from tadu.finding import Finding
from tadu.is_frozen_document import is_frozen_document
from tadu.scanned_documents import scanned_documents

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.fact_index import FactIndex


def fact_document_findings(top: Path, index: FactIndex, today: date) -> tuple[Finding, ...]:
    """D001 to D006 for every file some collection scans, in the checkout or an evidence root.

    A frozen file is skipped whole. Citations resolve against every collection; a tripwire fires
    only for a fact of a collection that scans the file.
    """
    owners: dict[tuple[Path, Path], list[int]] = {}
    for number, collection in enumerate(index.collections):
        for document in scanned_documents(top, collection):
            owners.setdefault(document, []).append(number)
    wires = [fact_tripwires(index, c, today) for c in index.collections]
    found: list[Finding] = []
    for (base, name), numbers in owners.items():
        shown = str(base / name)
        try:
            path = checkout_document_path(base, name)
            if path is None or is_frozen_document(path):
                continue
            if path.stat().st_size > MAX_DOCUMENT_BYTES:
                found.append(Finding("D006", "warning", shown, 0, "larger than 2 MB, skipped"))
                continue
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            found.append(Finding("D006", "warning", shown, 0, "not UTF-8 text, skipped"))
            continue
        except OSError:
            found.append(Finding("D006", "warning", shown, 0, "unreadable, skipped"))
            continue
        citations = find_citations(text)
        found += document_citation_findings(index, shown, citations, today)
        active = tuple(w for n in numbers for w in wires[n])
        found += document_tripwire_findings(
            shown, text, allowed_citations(index, citations), active
        )
    return tuple(sorted(found, key=lambda f: (f.path, f.line, f.code)))
