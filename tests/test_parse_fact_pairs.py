import pytest

from tadu.fact_usage_error import FactUsageError
from tadu.parse_fact_pairs import parse_fact_pairs


def test_split_at_the_first_equals() -> None:
    assert parse_fact_pairs(["title=a=b", "notes="]) == {"title": "a=b", "notes": ""}


def test_a_word_without_equals() -> None:
    with pytest.raises(FactUsageError, match="'title' is not key=value"):
        parse_fact_pairs(["title"])
