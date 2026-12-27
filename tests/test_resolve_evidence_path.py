from dataclasses import replace
from pathlib import Path

import pytest
from sample_fact_collection import sample_fact_collection

from tadu.evidence_error import EvidenceError
from tadu.fact_collection import FactCollection
from tadu.resolve_evidence_path import resolve_evidence_path
from tadu.signed_in_login import SIGNED_IN_LOGIN


def _collection(tmp_path: Path, roots: dict[str, Path] | None = None) -> FactCollection:
    return replace(sample_fact_collection(), directory=tmp_path, evidence_roots=roots or {})


def _code(collection: FactCollection, source: dict[str, object]) -> str:
    with pytest.raises(EvidenceError) as raised:
        resolve_evidence_path(collection, source)
    return raised.value.code


def test_relative_to_the_collection_directory(tmp_path: Path) -> None:
    (tmp_path / "evidencias con espacio").mkdir()
    (tmp_path / "evidencias con espacio" / "ñ.txt").write_text("x")
    source: dict[str, object] = {"path": "evidencias con espacio/ñ.txt"}
    assert resolve_evidence_path(_collection(tmp_path), source) == (
        tmp_path.resolve() / "evidencias con espacio" / "ñ.txt"
    )


def test_named_root_absolute_and_relative(tmp_path: Path) -> None:
    (tmp_path / "arc").mkdir()
    (tmp_path / "arc" / "a.txt").write_text("x")
    source: dict[str, object] = {"root": "arc", "path": "a.txt"}
    want = tmp_path.resolve() / "arc" / "a.txt"
    assert resolve_evidence_path(_collection(tmp_path, {"arc": Path("arc")}), source) == want
    assert resolve_evidence_path(_collection(tmp_path, {"arc": tmp_path / "arc"}), source) == want


def test_escape_by_dotdot_and_by_symlink(tmp_path: Path) -> None:
    (tmp_path / "arc").mkdir()
    (tmp_path / "out.txt").write_text("x")
    (tmp_path / "arc" / "link.txt").symlink_to(tmp_path / "out.txt")
    collection = _collection(tmp_path, {"arc": Path("arc")})
    assert _code(collection, {"root": "arc", "path": "../out.txt"}) == "V020"
    assert _code(collection, {"root": "arc", "path": "link.txt"}) == "V020"


def test_missing_root_and_file(tmp_path: Path) -> None:
    collection = _collection(tmp_path, {"gone": Path("gone")})
    assert _code(collection, {"root": "nope", "path": "a"}) == "V009"
    assert _code(collection, {"root": "gone", "path": "a"}) == "V009"
    assert _code(_collection(tmp_path), {"path": "a.txt"}) == "V009"


def test_nul_byte_in_the_path_is_v020(tmp_path: Path) -> None:
    assert _code(_collection(tmp_path), {"path": "a\0b"}) == "V020"


def _failing_resolve(bad: Path) -> object:
    real = Path.resolve

    def resolve(self: Path, *args: object, **kwargs: object) -> Path:
        if self == bad:
            message = "Symlink loop"
            raise RuntimeError(message)
        return real(self, *args, **kwargs)  # type: ignore[arg-type]

    return resolve


def test_a_root_that_cannot_be_resolved_is_v009(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(Path, "resolve", _failing_resolve(tmp_path / "loop"))
    collection = _collection(tmp_path, {"r": Path("loop")})
    assert _code(collection, {"root": "r", "path": "a"}) == "V009"


def test_a_path_that_cannot_be_resolved_is_v020(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(Path, "resolve", _failing_resolve(tmp_path.resolve() / "loop"))
    assert _code(_collection(tmp_path), {"path": "loop"}) == "V020"


def test_a_signed_in_person_is_told_the_root_is_not_read(tmp_path: Path) -> None:
    person = SIGNED_IN_LOGIN.set("ana")
    try:
        with pytest.raises(EvidenceError, match="not read on a board people sign in to") as raised:
            resolve_evidence_path(_collection(tmp_path), {"root": "arc", "path": "a.txt"})
    finally:
        SIGNED_IN_LOGIN.reset(person)
    assert raised.value.code == "V009"
