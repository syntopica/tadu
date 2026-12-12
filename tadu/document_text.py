"""The text of an evidence file."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.pdf_text import pdf_text
from tadu.text_suffixes import TEXT_SUFFIXES

if TYPE_CHECKING:
    from pathlib import Path


def document_text(path: Path, page: int | None) -> tuple[str | None, str]:
    """Text and a reason; `page` only applies to a PDF."""
    suffix = path.suffix.lower()
    if suffix in TEXT_SUFFIXES:
        return path.read_text(encoding="utf-8", errors="replace"), ""
    if suffix == ".pdf":
        return pdf_text(path, page)
    return None, "format not readable"
