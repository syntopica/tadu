from pathlib import Path

import pytest

from tadu.hash_and_quote import hash_and_quote


def test_hash_and_quote(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("hello there")
    check = hash_and_quote(tmp_path / "a.txt", {"quote": "Hello"})
    assert (check.quote, check.hash is not None, check.problem_code) == ("found", True, None)


def test_unreadable_file_is_v009(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(_path: Path) -> str:
        msg = "denied"
        raise PermissionError(msg)

    monkeypatch.setattr("tadu.hash_and_quote.file_sha256", refuse)
    check = hash_and_quote(tmp_path / "a.txt", {"quote": "x"})
    assert (check.quote, check.reason, check.problem_code) == (
        "unchecked",
        "evidence unreadable",
        "V009",
    )


def test_unreadable_text_is_v009(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(_path: Path, _page: int | None) -> tuple[str | None, str]:
        msg = "gone"
        raise FileNotFoundError(msg)

    monkeypatch.setattr("tadu.quote_check.document_text", refuse)
    assert hash_and_quote(tmp_path / "a.txt", {"quote": "x"}).problem_code == "V009"
