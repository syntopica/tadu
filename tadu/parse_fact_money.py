"""Parse a money value typed on the command line."""

from __future__ import annotations

from tadu.fact_currency_pattern import FACT_CURRENCY_PATTERN
from tadu.fact_money_amount_pattern import FACT_MONEY_AMOUNT_PATTERN


def parse_fact_money(text: str) -> dict[str, str]:
    """`AMOUNT` or `AMOUNT CUR` as a money object, EUR by default."""
    amount, _, rest = text.partition(" ")
    currency = rest or "EUR"
    if not (
        FACT_MONEY_AMOUNT_PATTERN.fullmatch(amount) and FACT_CURRENCY_PATTERN.fullmatch(currency)
    ):
        msg = f"money must be AMOUNT or AMOUNT CUR, such as 1234.56 EUR, not {text!r}"
        raise ValueError(msg)
    return {"amount": amount, "currency": currency}
