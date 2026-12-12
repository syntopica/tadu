from pathlib import Path

from tadu.fact_secret_findings import fact_secret_findings


def test_a_key_line_is_v015_at_its_line() -> None:
    text = "a\n-----BEGIN RSA PRIVATE KEY-----\n"
    found = fact_secret_findings(Path("x.json"), text)
    assert [(f.code, f.severity, f.line) for f in found] == [("V015", "warning", 2)]
    assert "BEGIN" not in found[0].message


def test_plain_text_has_none() -> None:
    assert fact_secret_findings(Path("x.json"), "nothing here\n") == ()
