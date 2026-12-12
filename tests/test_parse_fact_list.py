import pytest
from sample_fact_tree import A

from tadu.fact_write_error import FactWriteError
from tadu.parse_fact_list import parse_fact_list


def test_one_text_or_a_json_array() -> None:
    assert parse_fact_list("notes", "a, b") == ["a, b"]
    assert parse_fact_list("notes", '["a", "b"]') == ["a", "b"]
    assert parse_fact_list("related", f'["{A}"]') == [A]


@pytest.mark.parametrize("text", ["[a", "[1]", "[1.5]", '[" "]', '["a", null]', '[["a"]]'])
def test_refused(text: str) -> None:
    with pytest.raises(FactWriteError, match="notes: "):
        parse_fact_list("notes", text)


def test_related_holds_fact_ids() -> None:
    with pytest.raises(FactWriteError, match="related: must be a list of fact ids"):
        parse_fact_list("related", '["x"]')
