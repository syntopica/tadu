from pathlib import Path

import pytest
from sample_fact_tree import A, fact, tree

from tadu.apply_fact_changes import apply_fact_changes
from tadu.fact_write_error import FactWriteError


def test_set_and_clear(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    old = fact(A, notes=["n"], review_after="2027-01-01")
    changed = apply_fact_changes(collection, old, {"title": "T", "notes": "", "review_after": ""})
    assert changed["title"] == "T"
    assert "notes" not in changed
    assert "review_after" not in changed
    assert "notes" in old


def test_a_required_key_cannot_be_cleared(tmp_path: Path) -> None:
    with pytest.raises(FactWriteError, match="title: required, cannot be cleared"):
        apply_fact_changes(tree(tmp_path, []), fact(A), {"title": ""})
