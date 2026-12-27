import pytest

from tadu.fact_write_error import FactWriteError
from tadu.held_entries import held_entries


def test_the_entries_and_none_for_a_missing_key() -> None:
    assert held_entries({"sources": [1]}, "sources") == [1]
    assert held_entries({}, "sources") == []


@pytest.mark.parametrize("value", ["text", {"kind": "url"}, 0])
def test_another_value_is_refused(value: object) -> None:
    with pytest.raises(FactWriteError, match="other than a list"):
        held_entries({"sources": value}, "sources")
