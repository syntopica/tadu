from pathlib import Path

import pytest

from tadu import quote_check as module
from tadu.quote_check import quote_check


def _file(tmp_path: Path, text: str = "La Señal\nfuerte") -> Path:
    path = tmp_path / "a.txt"
    path.write_text(text, encoding="utf-8")
    return path


def test_found_and_missing(tmp_path: Path) -> None:
    path = _file(tmp_path)
    assert quote_check(path, {"quote": "señal fuerte", "page": 4}).quote == "found"
    gone = quote_check(path, {"quote": "señ-\nal"})
    assert (gone.quote, gone.problem_code) == ("missing", "V019")


def test_unreadable_format_is_v010(tmp_path: Path) -> None:
    check = quote_check(tmp_path / "a.png", {"quote": "x"})
    assert (check.quote, check.reason, check.problem_code) == (
        "unchecked",
        "format not readable",
        "V010",
    )


def test_no_quote(tmp_path: Path) -> None:
    check = quote_check(_file(tmp_path), {})
    assert (check.quote, check.reason, check.problem_code) == ("unchecked", "no quote", None)


def test_pdf_page_found_and_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(module, "document_text", lambda _p, _page: ("alpha one", ""))
    on = quote_check(Path("a.pdf"), {"quote": "Alpha", "page": 1})
    assert on.quote == "found-on-page"
    off = quote_check(Path("a.pdf"), {"quote": "beta", "page": 1})
    assert (off.quote, off.problem_code, off.message) == (
        "missing",
        "V019",
        "quote not found on page 1",
    )
    assert quote_check(Path("a.pdf"), {"quote": "alpha", "page": True}).quote == "found"
