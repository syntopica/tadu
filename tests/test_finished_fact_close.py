import json
from pathlib import Path

from sample_fact_tree import A, fact, tree

from tadu.finished_fact_close import finished_fact_close


def put(tmp_path: Path, folder: str, text: str) -> None:
    (tmp_path / folder).mkdir(exist_ok=True)
    (tmp_path / folder / f"{A}.json").write_text(text)


def test_a_fact_in_both_folders_is_found(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    put(tmp_path, "open", "{}")
    put(tmp_path, "closed", json.dumps(fact(A)))
    found = finished_fact_close(collection, A, "verified")
    assert found is not None
    assert found[0]["id"] == A
    assert found[1] == tmp_path / "open" / f"{A}.json"


def test_other_cases_are_none(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    assert finished_fact_close(collection, A, "verified") is None
    put(tmp_path, "open", "{}")
    assert finished_fact_close(collection, A, "verified") is None
    put(tmp_path, "closed", json.dumps(fact(A)))
    assert finished_fact_close(collection, A, "dropped") is None
    put(tmp_path, "closed", "[]")
    assert finished_fact_close(collection, A, "verified") is None
    put(tmp_path, "closed", "{not json")
    assert finished_fact_close(collection, A, "verified") is None
