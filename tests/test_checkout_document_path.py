from pathlib import Path

import pytest

from tadu.checkout_document_path import checkout_document_path


def test_a_file_inside_the_checkout(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("x")
    assert checkout_document_path(tmp_path, Path("a.md")) == tmp_path / "a.md"


def test_a_missing_file_a_directory_and_a_dangling_link_are_none(tmp_path: Path) -> None:
    (tmp_path / "d").mkdir()
    (tmp_path / "dangling").symlink_to("nowhere")
    for name in ("gone.md", "d", "dangling"):
        assert checkout_document_path(tmp_path, Path(name)) is None


def test_a_link_that_leaves_the_checkout_is_none(tmp_path: Path) -> None:
    (tmp_path / "out.md").write_text("x")
    top = tmp_path / "top"
    top.mkdir()
    (top / "link.md").symlink_to(tmp_path / "out.md")
    assert checkout_document_path(top, Path("link.md")) is None


def test_a_symlink_loop_is_an_oserror(tmp_path: Path) -> None:
    (tmp_path / "a.md").symlink_to("b.md")
    (tmp_path / "b.md").symlink_to("a.md")
    with pytest.raises(OSError):  # noqa: PT011 - the loop's own errno differs by version
        checkout_document_path(tmp_path, Path("a.md"))


def test_a_runtime_error_from_resolve_is_an_oserror(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def resolve(*_args: object, **_kwargs: object) -> Path:
        message = "Symlink loop"
        raise RuntimeError(message)

    monkeypatch.setattr(Path, "resolve", resolve)
    with pytest.raises(OSError, match="cannot be resolved"):
        checkout_document_path(tmp_path, Path("a.md"))
