from dataclasses import replace
from pathlib import Path

from sample_fact_collection import sample_fact_collection

from tadu.collection_in_scope import collection_in_scope


def test_a_collection_directory_selects_only_itself(tmp_path: Path) -> None:
    for name in ("a", "b"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "tadu-facts.json").write_text("{}")
    a, b = (replace(sample_fact_collection(), directory=tmp_path / n) for n in ("a", "b"))
    assert collection_in_scope(a, tmp_path / "a")
    assert not collection_in_scope(b, tmp_path / "a")
    assert collection_in_scope(a, tmp_path)
    assert collection_in_scope(b, tmp_path)
