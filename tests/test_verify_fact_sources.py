import hashlib
from dataclasses import replace
from pathlib import Path

import pytest
from sample_fact_collection import sample_fact_collection

from tadu.fact_collection import FactCollection
from tadu.fact_write_error import FactWriteError
from tadu.source_check import SourceCheck
from tadu.verify_fact_sources import verify_fact_sources


def collection(tmp_path: Path) -> FactCollection:
    return replace(sample_fact_collection(), directory=tmp_path)


def document(tmp_path: Path, text: str = "notified on 14 March") -> dict[str, object]:
    (tmp_path / "p.txt").write_text(text)
    return {
        "kind": "document",
        "path": "p.txt",
        "sha256": hashlib.sha256(text.encode()).hexdigest(),
        "quote": "notified on 14 march",
    }


def test_a_document_gets_its_checks(tmp_path: Path) -> None:
    source = document(tmp_path)
    out = verify_fact_sources(collection(tmp_path), {"sources": [source]})
    assert out == [{**source, "checks": {"hash": "ok", "quote": "found"}}]


def test_a_ruling_with_path_and_hash_gets_checks_and_other_kinds_none(tmp_path: Path) -> None:
    ruling = {**document(tmp_path), "kind": "ruling", "court": "TS", "date": "2026-01-01"}
    bare = {"kind": "ruling", "court": "TS", "date": "2026-01-01", "path": "p.txt"}
    url = {"kind": "url", "url": "u", "retrieved": "2026-01-01", "quote": "q"}
    out = verify_fact_sources(collection(tmp_path), {"sources": [ruling, bare, url, 5]})
    assert out[0]["checks"] == {"hash": "ok", "quote": "found"}  # type: ignore[index]
    assert out[1:] == [bare, url, 5]


def test_an_unchecked_quote_keeps_its_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    unchecked = SourceCheck("h", "unchecked", "pdftotext missing", "V010", "quote unchecked")
    monkeypatch.setattr("tadu.verify_fact_sources.check_source", lambda *_: unchecked)
    out = verify_fact_sources(collection(tmp_path), {"sources": [document(tmp_path)]})
    assert out[0]["checks"] == {  # type: ignore[index]
        "hash": "ok",
        "quote": "unchecked",
        "reason": "pdftotext missing",
    }


@pytest.mark.parametrize("sources", [None, [], "x"])
def test_no_sources_are_refused(tmp_path: Path, sources: object) -> None:
    with pytest.raises(FactWriteError) as refused:
        verify_fact_sources(collection(tmp_path), {"sources": sources})
    assert refused.value.problems == ("sources: needs at least one source",)


def test_every_failing_source_is_named(tmp_path: Path) -> None:
    changed = {**document(tmp_path), "sha256": "0" * 64}
    gone = {**document(tmp_path), "path": "nope.txt"}
    wrong = {**document(tmp_path), "quote": "absent words"}
    with pytest.raises(FactWriteError) as refused:
        verify_fact_sources(collection(tmp_path), {"sources": [changed, gone, wrong]})
    codes = [p.split()[1] for p in refused.value.problems]
    assert codes == ["V008", "V009", "V019"]
    assert refused.value.problems[0].startswith("sources[0]: V008")
