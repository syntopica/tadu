from tadu.fact_layout import FACT_CLOSED, FACT_MANIFEST, FACT_OPEN


def test_names() -> None:
    assert (FACT_MANIFEST, FACT_OPEN, FACT_CLOSED) == ("tadu-facts.json", "open", "closed")
