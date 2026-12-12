import hashlib
from dataclasses import replace
from pathlib import Path

from sample_fact_collection import sample_fact_collection

from tadu.check_source import check_source
from tadu.fact_collection import FactCollection


def _collection(tmp_path: Path, roots: dict[str, Path] | None = None) -> FactCollection:
    return replace(sample_fact_collection(), directory=tmp_path, evidence_roots=roots or {})


def _document(tmp_path: Path, name: str = "a.txt") -> dict[str, object]:
    body = b"Se\xc3\xb1al fuerte"
    (tmp_path / name).write_bytes(body)
    return {
        "kind": "document",
        "path": name,
        "sha256": hashlib.sha256(body).hexdigest(),
        "quote": "señal FUERTE",
    }


def test_clean_document(tmp_path: Path) -> None:
    source = _document(tmp_path)
    check = check_source(_collection(tmp_path), source)
    assert (check.hash, check.quote, check.problem_code) == (source["sha256"], "found", None)


def test_hash_mismatch_still_reports_the_quote(tmp_path: Path) -> None:
    source = {**_document(tmp_path), "sha256": "0" * 64}
    check = check_source(_collection(tmp_path), source)
    assert (check.problem_code, check.quote) == ("V008", "found")


def test_ruling_with_a_path_is_checked(tmp_path: Path) -> None:
    source = {**_document(tmp_path), "kind": "ruling"}
    assert check_source(_collection(tmp_path), source).quote == "found"


def test_other_kinds_are_not_documents(tmp_path: Path) -> None:
    sources: list[dict[str, object]] = [{"kind": "url"}, {"kind": "ruling"}, {"kind": "document"}]
    for source in sources:
        check = check_source(_collection(tmp_path), source)
        assert (check.quote, check.reason, check.problem_code) == (
            "unchecked",
            "not a document",
            None,
        )


def test_evidence_problems_carry_their_code(tmp_path: Path) -> None:
    source = _document(tmp_path)
    assert check_source(_collection(tmp_path), {**source, "path": "no.txt"}).problem_code == "V009"
    assert check_source(_collection(tmp_path), {**source, "path": "../x"}).problem_code == "V020"


def test_unreadable_format_is_v010(tmp_path: Path) -> None:
    source = {**_document(tmp_path, "a.png"), "sha256": None}
    check = check_source(_collection(tmp_path), source)
    assert (check.quote, check.reason, check.problem_code) == (
        "unchecked",
        "format not readable",
        "V010",
    )
