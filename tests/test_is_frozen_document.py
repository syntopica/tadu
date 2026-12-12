from pathlib import Path

from tadu.is_frozen_document import is_frozen_document


def test_only_a_first_line_marker_freezes(tmp_path: Path) -> None:
    (tmp_path / "a").write_text("<!-- tadu:frozen -->\ntext\n")
    (tmp_path / "b").write_text("text\n<!-- tadu:frozen -->\n")
    (tmp_path / "c").write_bytes(b"\xff")
    assert is_frozen_document(tmp_path / "a")
    assert not is_frozen_document(tmp_path / "b")
    assert not is_frozen_document(tmp_path / "c")
    assert not is_frozen_document(tmp_path / "missing")


def test_only_the_first_128_bytes_are_read(tmp_path: Path) -> None:
    (tmp_path / "a").write_bytes(b"<!-- tadu:frozen -->   \r\n" + b"x" * 1_000_000)
    (tmp_path / "b").write_bytes(b"x" * 1_000_000)
    (tmp_path / "c").write_bytes(b" " * 200 + b"<!-- tadu:frozen -->\n")
    assert is_frozen_document(tmp_path / "a")
    assert not is_frozen_document(tmp_path / "b")
    assert not is_frozen_document(tmp_path / "c")
