from tadu.fact_check_line import fact_check_line
from tadu.source_check import SourceCheck


def test_ok() -> None:
    found = SourceCheck("a" * 64, "found", "", None, "")
    source: dict[str, object] = {"kind": "document", "sha256": "a" * 64}
    assert fact_check_line(0, source, found) == "0 document hash=ok quote=found reason='' code=-"


def test_differs_with_its_code() -> None:
    found = SourceCheck("b" * 64, "missing", "", "V008", "x")
    line = fact_check_line(2, {"kind": "document", "sha256": "a" * 64}, found)
    assert line == "2 document hash=differs quote=missing reason='' code=V008"


def test_no_hash() -> None:
    found = SourceCheck(None, "unchecked", "not a document", None, "")
    assert fact_check_line(1, {"kind": "url"}, found) == (
        "1 url hash=- quote=unchecked reason='not a document' code=-"
    )
