from dataclasses import replace
from pathlib import Path

import pytest
from sample_fact_collection import sample_fact_collection

from tadu.evidence_error import EvidenceError
from tadu.fact_collection import FactCollection
from tadu.resolve_evidence_path import resolve_evidence_path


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
