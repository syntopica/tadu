import json
from pathlib import Path

from sample_fact_tree import A, fact

from tadu.same_fact_file import same_fact_file


def test_layout_does_not_matter(tmp_path: Path) -> None:
    path = tmp_path / "f.json"
    path.write_text(json.dumps(fact(A), indent=4))
    assert same_fact_file(path, fact(A))
    assert not same_fact_file(path, fact(A, title="Other"))


def test_unreadable_or_not_an_object(tmp_path: Path) -> None:
    path = tmp_path / "f.json"
    assert not same_fact_file(path, fact(A))
    path.write_text("[1]")
    assert not same_fact_file(path, fact(A))
    path.write_text("{")
    assert not same_fact_file(path, fact(A))
