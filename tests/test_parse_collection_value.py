from pathlib import Path

import pytest
from sample_fact_tree import tree

from tadu.fact_write_error import FactWriteError
from tadu.parse_collection_value import parse_collection_value


def test_typed_by_the_predicate(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    assert parse_collection_value(collection, "letter-received", "2026-03-14") == "2026-03-14"
    assert parse_collection_value(collection, "rent", "10 EUR") == {
        "amount": "10",
        "currency": "EUR",
    }


def test_undeclared_predicate(tmp_path: Path) -> None:
    with pytest.raises(FactWriteError, match="predicate: nope is not declared"):
        parse_collection_value(tree(tmp_path, []), "nope", "x")


def test_wrong_type(tmp_path: Path) -> None:
    with pytest.raises(FactWriteError, match="value: date must be"):
        parse_collection_value(tree(tmp_path, []), "letter-received", "soon")
