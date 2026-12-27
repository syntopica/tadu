from pathlib import Path

from tadu.holds_text import holds_text


def test_the_exact_text_only(tmp_path: Path) -> None:
    path = tmp_path / "a.json"
    assert not holds_text(path, "")
    path.write_bytes(b"a\r\n")
    assert holds_text(path, "a\r\n")
    assert not holds_text(path, "a\n")
