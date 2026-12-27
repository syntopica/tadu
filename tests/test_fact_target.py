import json
from pathlib import Path

import pytest
from sample_fact_tree import A, B, C, fact, tree

from tadu.fact_target import fact_target
from tadu.fact_usage_error import FactUsageError
from tadu.fact_write_error import FactWriteError


def test_by_id_or_prefix(tmp_path: Path) -> None:
    collection = tree(tmp_path, [fact(A, state="claimed"), fact(B, state="dropped"), fact(C)])
    found, path, text = fact_target(collection, "f-bbbbbbbb")
    assert json.loads(text)["id"] == C
    assert found["id"] == C
    assert path == tmp_path / "open" / f"{C}.json"
    assert fact_target(collection, B)[1] == tmp_path / "closed" / f"{B}.json"


def test_unknown_and_ambiguous(tmp_path: Path) -> None:
    collection = tree(tmp_path, [fact(A), fact(B)])
    with pytest.raises(FactUsageError, match=f"ambiguous.*{A}, {B}"):
        fact_target(collection, "f-aaaaaaaa")
    with pytest.raises(FactUsageError, match="no fact f-ffffffff"):
        fact_target(collection, "f-ffffffff")


def test_a_short_prefix_says_so(tmp_path: Path) -> None:
    with pytest.raises(FactUsageError, match="prefix too short"):
        fact_target(tree(tmp_path, [fact(A)]), "f-aaaa")


def test_a_file_named_after_another_fact_is_refused(tmp_path: Path) -> None:
    collection = tree(tmp_path, [fact(A)])
    (tmp_path / "open" / f"{A}.json").rename(tmp_path / "open" / f"{C}.json")
    with pytest.raises(FactWriteError, match=f"holds {A}, so its name must be"):
        fact_target(collection, A)


def test_a_fact_in_both_folders_is_only_for_the_command_that_finishes_it(tmp_path: Path) -> None:
    collection = tree(tmp_path, [fact(A, state="claimed"), fact(A, state="dropped")])
    with pytest.raises(FactWriteError, match="in open/ and closed/"):
        fact_target(collection, A)
    assert fact_target(collection, A, split=True)[1] == tmp_path / "open" / f"{A}.json"
