from tadu.fact_currency_pattern import FACT_CURRENCY_PATTERN


def test_codes() -> None:
    assert FACT_CURRENCY_PATTERN.fullmatch("EUR")
    assert not FACT_CURRENCY_PATTERN.fullmatch("eur")
