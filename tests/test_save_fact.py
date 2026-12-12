import json
from pathlib import Path

import pytest
from sample_fact_tree import A, fact, tree

from tadu.fact_write_error import FactWriteError
from tadu.save_fact import save_fact


def claimed(**change: object) -> dict[str, object]:
    out = fact(A, state="claimed", **change)
    for key in ("verified", "verified_by", "seal"):
        del out[key]
    return out


def test_a_new_fact_is_created_in_its_folder(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    path = save_fact(collection, claimed(), previous=None, write=True)
    assert path == tmp_path / "open" / f"{A}.json"
    assert json.loads(path.read_text())["state"] == "claimed"


def test_a_dry_run_writes_nothing(tmp_path: Path) -> None:
    path = save_fact(tree(tmp_path, []), claimed(), previous=None, write=False)
    assert path == tmp_path / "open" / f"{A}.json"
    assert not path.exists()


def test_an_invalid_fact_is_refused(tmp_path: Path) -> None:
    with pytest.raises(FactWriteError) as refused:
        save_fact(tree(tmp_path, []), claimed(topic="nope"), previous=None, write=True)
    assert any(p.startswith("topic") for p in refused.value.problems)
    assert not (tmp_path / "open").exists()


def test_a_change_in_place_replaces_the_file(tmp_path: Path) -> None:
    collection = tree(tmp_path, [claimed()])
    path = tmp_path / "open" / f"{A}.json"
    save_fact(collection, claimed(title="New"), previous=path, write=True)
    assert json.loads(path.read_text())["title"] == "New"


def closing() -> dict[str, object]:
    return claimed() | {
        "state": "dropped",
        "closed": "2026-12-12",
        "resolution": "No longer needed",
    }


def test_a_move_removes_the_source_after_creating_the_destination(tmp_path: Path) -> None:
    collection = tree(tmp_path, [claimed()])
    old = tmp_path / "open" / f"{A}.json"
    path = save_fact(collection, closing(), previous=old, write=True)
    assert path == tmp_path / "closed" / f"{A}.json"
    assert path.exists()
    assert not old.exists()


def test_a_rerun_after_an_interrupted_move_finishes_it(tmp_path: Path) -> None:
    collection = tree(tmp_path, [claimed(), closing()])
    old = tmp_path / "open" / f"{A}.json"
    save_fact(collection, closing(), previous=old, write=True)
    assert not old.exists()
    assert (tmp_path / "closed" / f"{A}.json").exists()


def test_a_different_file_in_the_way_is_refused(tmp_path: Path) -> None:
    other = closing() | {"resolution": "Another reason"}
    collection = tree(tmp_path, [claimed(), other])
    old = tmp_path / "open" / f"{A}.json"
    with pytest.raises(FactWriteError, match="already exists with different content"):
        save_fact(collection, closing(), previous=old, write=True)
    assert old.exists()


def test_a_float_anywhere_is_refused(tmp_path: Path) -> None:
    with pytest.raises(FactWriteError, match=r"x-extra\[1\]: must not be a float"):
        save_fact(tree(tmp_path, []), claimed(**{"x-extra": [1, 2.5]}), previous=None, write=True)


def test_the_guard_compares_with_the_text_that_was_read(tmp_path: Path) -> None:
    collection = tree(tmp_path, [claimed()])
    path = tmp_path / "open" / f"{A}.json"
    with pytest.raises(FactWriteError, match="changed while tadu worked"):
        save_fact(collection, claimed(title="New"), previous=path, write=True, before="stale")
    assert json.loads(path.read_text())["title"] != "New"
