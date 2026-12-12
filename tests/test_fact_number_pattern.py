from tadu.fact_number_pattern import FACT_NUMBER_PATTERN


def test_numbers() -> None:
    assert FACT_NUMBER_PATTERN.fullmatch("-1.2345")
    assert not FACT_NUMBER_PATTERN.fullmatch("1e5")
