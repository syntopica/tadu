from tadu.fact_money_amount_pattern import FACT_MONEY_AMOUNT_PATTERN


def test_amounts() -> None:
    assert FACT_MONEY_AMOUNT_PATTERN.fullmatch("-12.5")
    assert not FACT_MONEY_AMOUNT_PATTERN.fullmatch("1.234,56")
    assert not FACT_MONEY_AMOUNT_PATTERN.fullmatch("1.234")
