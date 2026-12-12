from pathlib import Path

import pytest
from sample_fact_tree import A, B, C, fact, tree

from tadu.fact_target import fact_target
from tadu.fact_usage_error import FactUsageError


def test_by_id_or_prefix(tmp_path: Path) -> None:
    collection = tree(tmp_path, [fact(A, state="claimed"), fact(B, state="dropped"), fact(C)])
    found, path = fact_target(collection, "f-bbbbbbbb")
    assert found["id"] == C
    assert path == tmp_path / "open" / f"{C}.json"
    assert fact_target(collection, B)[1] == tmp_path / "closed" / f"{B}.json"


def test_unknown_and_ambiguous(tmp_path: Path) -> None:
    collection = tree(tmp_path, [fact(A), fact(B)])
    with pytest.raises(FactUsageError, match=f"ambiguous.*{A}, {B}"):
        fact_target(collection, "f-aaaaaaaa")
    with pytest.raises(FactUsageError, match="no fact f-ffffffff"):
        fact_target(collection, "f-ffffffff")
