from datetime import date

from sample_fact_collection import sample_fact_collection

from tadu.fact_is_stale import fact_is_stale


def test_boundary() -> None:
    col = sample_fact_collection()
    fact: dict[str, object] = {"predicate": "rent", "as_of": "2026-01-01"}
    assert not fact_is_stale(col, fact, date(2026, 1, 31))
    assert fact_is_stale(col, fact, date(2026, 2, 1))
