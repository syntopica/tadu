from pathlib import Path

import pytest
from fact_context import fact_context
from sample_fact_tree import A
from sealed_fact import sealed_fact

from tadu.fact_file import FactFile
from tadu.fact_record_findings import fact_record_findings


def codes(tmp_path: Path, **change: object) -> list[tuple[str, str]]:
    collection, files, _ = fact_context(tmp_path, [sealed_fact(A, **change)])
    return [(f.code, f.message) for f in fact_record_findings(files[0], collection)]


def test_a_sound_fact_has_none(tmp_path: Path) -> None:
    assert codes(tmp_path) == []


def test_unreadable_file_is_v001_with_its_problem(tmp_path: Path) -> None:
    collection, _, _ = fact_context(tmp_path, [])
    file = FactFile(tmp_path / "open" / "x.json", "open", None, "duplicate key")
    found = fact_record_findings(file, collection)
    assert [(f.code, f.severity, f.message) for f in found] == [("V001", "error", "duplicate key")]


def test_invalid_structure_is_one_v001_listing_every_problem(tmp_path: Path) -> None:
    found = codes(tmp_path, title="", subject="Bad Subject")
    assert [c for c, _ in found] == ["V001"]
    assert "title" in found[0][1]
    assert "subject" in found[0][1]
    assert "; " in found[0][1]


def test_newer_version_is_v002_warning(tmp_path: Path) -> None:
    collection, files, _ = fact_context(tmp_path, [sealed_fact(A, tadu=3)])
    found = fact_record_findings(files[0], collection)
    assert [(f.code, f.severity) for f in found] == [("V002", "warning")]


@pytest.mark.parametrize(
    ("change", "code"),
    [
        ({"topic": "other"}, "V005"),
        ({"predicate": "nope"}, "V005"),
        ({"value": "yesterday"}, "V005"),
        ({"value": None}, "V017"),
        ({"tripwires": ["(open"]}, "V021"),
    ],
)
def test_content_problems_each_with_their_code(
    tmp_path: Path, change: dict[str, object], code: str
) -> None:
    assert [c for c, _ in codes(tmp_path, **change)] == [code]


def test_unknown_seal_algorithm_is_not_structural(tmp_path: Path) -> None:
    assert codes(tmp_path, seal="blake3:abc") == []
