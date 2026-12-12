import pytest

from tadu.parse_fact_money import parse_fact_money


def test_default_and_explicit_currency() -> None:
    assert parse_fact_money("-1.5") == {"amount": "-1.5", "currency": "EUR"}
    assert parse_fact_money("95 USD") == {"amount": "95", "currency": "USD"}


@pytest.mark.parametrize("text", ["1.234,56", "5 euro", "", "1 EUR x"])
def test_refused(text: str) -> None:
    with pytest.raises(ValueError, match="AMOUNT or AMOUNT CUR"):
        parse_fact_money(text)
