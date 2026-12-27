import io
import sys

import pytest

from tadu.utf8_output import utf8_output


@pytest.mark.parametrize(
    ("platform", "named", "written"),
    [
        ("win32", "", "¿日".encode()),
        ("win32", "cp1252", b"\xbf"),
        ("linux", "", b"\xbf"),
    ],
)
def test_redirected_output_is_utf_8_on_windows(
    monkeypatch: pytest.MonkeyPatch, platform: str, named: str, written: bytes
) -> None:
    raw = io.BytesIO()
    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.setenv("PYTHONIOENCODING", named)
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(raw, encoding="cp1252", errors="ignore"))
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    utf8_output()
    sys.stdout.write("¿日")
    sys.stdout.flush()
    assert raw.getvalue() == written
