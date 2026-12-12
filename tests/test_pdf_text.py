import shutil
import subprocess
from pathlib import Path

import pytest

from tadu.pdf_text import pdf_text

_SEEN: dict[str, object] = {}
PDF = b"""%PDF-1.1
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Kids[3 0 R 5 0 R]/Count 2>>endobj
3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 100]/Contents 4 0 R/Resources<</Font<</F1 7 0 R>>>>>>endobj
4 0 obj<</Length 36>>stream
BT /F1 12 Tf 10 50 Td (alpha one) Tj ET
endstream endobj
5 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 100]/Contents 6 0 R/Resources<</Font<</F1 7 0 R>>>>>>endobj
6 0 obj<</Length 36>>stream
BT /F1 12 Tf 10 50 Td (beta two) Tj ET
endstream endobj
7 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj
trailer<</Root 1 0 R>>
"""


@pytest.mark.skipif(shutil.which("pdftotext") is None, reason="needs pdftotext")
def test_reads_a_whole_pdf_and_one_page(tmp_path: Path) -> None:
    path = tmp_path / "a.pdf"
    path.write_bytes(PDF)
    whole, _ = pdf_text(path, None)
    second, _ = pdf_text(path, 2)
    assert whole is not None
    assert "alpha one" in whole
    assert "beta two" in whole
    assert second is not None
    assert "beta" in second
    assert "alpha" not in second


@pytest.mark.skipif(shutil.which("pdftotext") is None, reason="needs pdftotext")
def test_a_broken_pdf_is_a_failure(tmp_path: Path) -> None:
    (tmp_path / "b.pdf").write_bytes(b"not a pdf")
    assert pdf_text(tmp_path / "b.pdf", None) == (None, "pdftotext failed")


def test_no_pdftotext(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("tadu.pdf_text.shutil.which", lambda _name: None)
    assert pdf_text(Path("x.pdf"), None) == (None, "no pdftotext")


def _fake(monkeypatch: pytest.MonkeyPatch, **result: object) -> list[list[str]]:
    calls: list[list[str]] = []
    seen = _SEEN

    def run(args: list[str], **kw: object) -> subprocess.CompletedProcess[str]:
        calls.append(args)
        seen.update(kw)
        if "raises" in result:
            raise result["raises"]  # type: ignore[misc]
        return subprocess.CompletedProcess(
            args, int(str(result.get("code", 0))), str(result.get("out", "")), ""
        )

    monkeypatch.setattr("tadu.pdf_text.shutil.which", lambda _name: "/bin/pdftotext")
    monkeypatch.setattr("tadu.pdf_text.subprocess.run", run)
    return calls


def test_page_arguments_and_text(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _fake(monkeypatch, out="hello")
    assert pdf_text(Path("x.pdf"), 3) == ("hello", "")
    assert calls[0] == ["/bin/pdftotext", "-layout", "-f", "3", "-l", "3", "x.pdf", "-"]


def test_empty_output_is_no_text_layer(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake(monkeypatch, out=" \n")
    assert pdf_text(Path("x.pdf"), None) == (None, "no text layer")


def test_failure_and_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake(monkeypatch, code=1)
    assert pdf_text(Path("x.pdf"), None) == (None, "pdftotext failed")
    _fake(monkeypatch, raises=subprocess.TimeoutExpired("pdftotext", 60))
    assert pdf_text(Path("x.pdf"), None) == (None, "pdftotext failed")


def test_output_is_decoded_leniently(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake(monkeypatch, out="x")
    pdf_text(Path("x.pdf"), None)
    assert (_SEEN["encoding"], _SEEN["errors"]) == ("utf-8", "replace")
