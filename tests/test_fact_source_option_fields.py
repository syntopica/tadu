from tadu.fact_source_option_fields import FACT_SOURCE_OPTION_FIELDS


def test_union_without_repeats() -> None:
    assert len(FACT_SOURCE_OPTION_FIELDS) == len(set(FACT_SOURCE_OPTION_FIELDS))
    assert FACT_SOURCE_OPTION_FIELDS[:3] == ("root", "path", "page")
    assert {"from", "by", "ecli", "version_date"} <= set(FACT_SOURCE_OPTION_FIELDS)
