"""Run the machine checks on one source."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from tadu.evidence_error import EvidenceError
from tadu.file_sha256 import file_sha256
from tadu.is_filled_text import is_filled_text
from tadu.quote_check import quote_check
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
    digest = file_sha256(path)
    found = replace(quote_check(path, source), hash=digest)
    expected = source.get("sha256")
    if is_filled_text(expected) and expected != digest:
        return replace(found, problem_code="V008", message="document hash differs from the file")
    return found
