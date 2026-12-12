from pathlib import Path

import pytest
from sample_fact_tree import A, fact, tree

from tadu.fact_write_error import FactWriteError
from tadu.parse_fact_changes import parse_fact_changes


def test_lists_values_and_texts(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    pairs = {"title": "T", "notes": '["a"]', "value": "2026-01-02", "links": "u"}
    assert parse_fact_changes(collection, fact(A), pairs) == {
        "title": "T",
        "notes": ["a"],
        "value": "2026-01-02",
        "links": ["u"],
    }


def test_the_value_follows_a_changed_predicate(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    pairs = {"value": "5 EUR", "predicate": "rent"}
    assert parse_fact_changes(collection, fact(A), pairs)["value"] == {
        "amount": "5",
        "currency": "EUR",
    }
    with pytest.raises(FactWriteError, match="value: date must be"):
        parse_fact_changes(collection, fact(A), {"value": "5 EUR"})
