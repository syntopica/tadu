import pytest

from tadu.is_fact_money import is_fact_money


def test_money() -> None:
    assert is_fact_money({"amount": "1.5", "currency": "EUR"})


@pytest.mark.parametrize(
    "value",
    [
        {"amount": "1.234", "currency": "EUR"},
        {"amount": 1.5, "currency": "EUR"},
        {"amount": "1", "currency": "EUR", "x": 1},
        {"amount": "1", "currency": "eur"},
        {"amount": "1", "currency": 3},
        "1 EUR",
    ],
)
def test_refused(value: object) -> None:
    assert not is_fact_money(value)
