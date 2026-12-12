"""Run the machine checks on one source."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from tadu.evidence_error import EvidenceError
from tadu.hash_and_quote import hash_and_quote
from tadu.is_filled_text import is_filled_text
from tadu.resolve_evidence_path import resolve_evidence_path
from tadu.source_check import SourceCheck

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def check_source(collection: FactCollection, source: dict[str, object]) -> SourceCheck:
    """Hash and quote results for a document or a ruling with a path."""
    if source.get("kind") not in ("document", "ruling") or not is_filled_text(source.get("path")):
        return SourceCheck(None, "unchecked", "not a document", None, "")
    try:
        path = resolve_evidence_path(collection, source)
    except EvidenceError as error:
        return SourceCheck(None, "unchecked", "evidence unavailable", error.code, error.message)
    found = hash_and_quote(path, source)
    expected = source.get("sha256")
    if found.hash is not None and is_filled_text(expected) and expected != found.hash:
        said = f"quote {found.quote}" + (f" ({found.message})" if found.message else "")
        message = f"document hash differs from the file; {said}"
        return replace(found, problem_code="V008", message=message)
    return found
