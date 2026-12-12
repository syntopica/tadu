from tadu.fact_source_date_fields import FACT_SOURCE_DATE_FIELDS


def test_date_fields() -> None:
    assert "retrieved" in FACT_SOURCE_DATE_FIELDS
