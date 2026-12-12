from pathlib import Path

import pytest

from tadu import document_text as module
from tadu.document_text import document_text


def test_reads_text_files_and_ignores_the_page(tmp_path: Path) -> None:
    (tmp_path / "a.TXT").write_text("hola", encoding="utf-8")
    assert document_text(tmp_path / "a.TXT", 5) == ("hola", "")


def test_png_is_not_readable(tmp_path: Path) -> None:
    assert document_text(tmp_path / "a.png", None) == (None, "format not readable")


def test_pdf_goes_through_pdftotext(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(module, "pdf_text", lambda path, page: (f"{path.name}{page}", ""))
    assert document_text(Path("a.pdf"), 2) == ("a.pdf2", "")
