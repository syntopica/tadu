import pytest

from tadu.fact_write_error import FactWriteError
from tadu.parse_fact_list import parse_fact_list


def test_one_text_or_a_json_array() -> None:
    assert parse_fact_list("notes", "a, b") == ["a, b"]
    assert parse_fact_list("notes", '["a", "b"]') == ["a", "b"]


def test_bad_json() -> None:
    with pytest.raises(FactWriteError, match="notes: not a JSON array"):
        parse_fact_list("notes", "[a")
