import json
from pathlib import Path

import pytest
from sample_fact_tree import A, fact, tree

from tadu.fact_write_error import FactWriteError
from tadu.finished_fact_close import finished_fact_close


def put(tmp_path: Path, folder: str, data: object) -> None:
    (tmp_path / folder).mkdir(exist_ok=True)
    text = data if isinstance(data, str) else json.dumps(data)
    (tmp_path / folder / f"{A}.json").write_text(text)


def claimed() -> dict[str, object]:
    out = fact(A, state="claimed")
    for key in ("verified", "verified_by", "seal"):
        del out[key]
    return out


def test_the_claimed_or_the_closed_form_in_open_is_found(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    put(tmp_path, "closed", fact(A))
    for left in (claimed(), fact(A)):
        put(tmp_path, "open", left)
        found = finished_fact_close(collection, A, "verified")
        assert found is not None
        assert (found[0]["id"], found[1]) == (A, tmp_path / "open" / f"{A}.json")


def test_checks_added_by_the_close_do_not_count_as_an_edit(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    put(tmp_path, "closed", fact(A))
    old = claimed()
    old["sources"] = [{k: v for k, v in s.items() if k != "checks"} for s in old["sources"]]  # type: ignore[attr-defined]
    put(tmp_path, "open", old)
    assert finished_fact_close(collection, A, "verified") is not None


def test_a_claimed_fact_with_no_sources_is_compared_too(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    bare = {k: v for k, v in claimed().items() if k != "sources"}
    put(tmp_path, "open", bare)
    put(tmp_path, "closed", {**fact(A), "sources": [5]})
    with pytest.raises(FactWriteError):
        finished_fact_close(collection, A, "verified")
    put(tmp_path, "open", {**bare, "sources": 5})
    put(tmp_path, "closed", {**fact(A), "sources": 5})
    assert finished_fact_close(collection, A, "verified") is not None


def test_an_edited_open_copy_is_refused_naming_both(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    put(tmp_path, "closed", fact(A))
    put(tmp_path, "open", {**claimed(), "title": "Edited"})
    with pytest.raises(FactWriteError) as refused:
        finished_fact_close(collection, A, "verified")
    assert "open" in refused.value.problems[0]
    assert "closed" in refused.value.problems[0]


def test_other_cases_are_none(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    assert finished_fact_close(collection, A, "verified") is None
    put(tmp_path, "open", claimed())
    assert finished_fact_close(collection, A, "verified") is None
    put(tmp_path, "closed", fact(A))
    assert finished_fact_close(collection, A, "dropped") is None
    put(tmp_path, "closed", "[]")
    assert finished_fact_close(collection, A, "verified") is None
    put(tmp_path, "closed", "{not json")
    assert finished_fact_close(collection, A, "verified") is None
    put(tmp_path, "closed", fact(A))
    put(tmp_path, "open", "[]")
    assert finished_fact_close(collection, A, "verified") is None


def test_empty_values_a_write_leaves_out_do_not_count_as_an_edit(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    put(tmp_path, "closed", fact(A))
    put(tmp_path, "open", {**claimed(), "notes": []})
    assert finished_fact_close(collection, A, "verified") is not None
