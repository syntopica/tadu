from tadu.fact_id_pattern import FACT_ID_PATTERN
from tadu.new_fact_id import new_fact_id


def test_new_fact_id_matches_pattern_and_differs() -> None:
    first = new_fact_id()
    assert FACT_ID_PATTERN.match(first)
    assert first != new_fact_id()
