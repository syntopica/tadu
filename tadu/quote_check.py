"""Look for a source's quote in its file."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.document_text import document_text
from tadu.quote_found import quote_found
from tadu.source_check import SourceCheck

if TYPE_CHECKING:
    from pathlib import Path


def quote_check(path: Path, source: dict[str, object]) -> SourceCheck:
    """The quote result; the hash is left for the caller."""
    quote = source.get("quote")
    if not (isinstance(quote, str) and quote.strip()):
        return SourceCheck(None, "unchecked", "no quote", None, "")
    page = source.get("page")
    page = page if isinstance(page, int) and not isinstance(page, bool) else None
    text, reason = document_text(path, page)
    if text is None:
        return SourceCheck(None, "unchecked", reason, "V010", f"quote unchecked: {reason}")
    on_page = page is not None and path.suffix.lower() == ".pdf"
    if quote_found(text, quote):
        return SourceCheck(None, "found-on-page" if on_page else "found", "", None, "")
    where = f"page {page}" if on_page else "the document"
    return SourceCheck(None, "missing", "", "V019", f"quote not found on {where}")
