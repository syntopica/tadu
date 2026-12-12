"""Whether a stored value is a money object."""

from __future__ import annotations

from tadu.fact_currency_pattern import FACT_CURRENCY_PATTERN
from tadu.fact_money_amount_pattern import FACT_MONEY_AMOUNT_PATTERN


def is_fact_money(value: object) -> bool:
    """True for exactly an `amount` string and a `currency` code."""
    return (
        isinstance(value, dict)
        and set(value) == {"amount", "currency"}
        and isinstance(value["amount"], str)
        and isinstance(value["currency"], str)
        and FACT_MONEY_AMOUNT_PATTERN.fullmatch(value["amount"]) is not None
        and FACT_CURRENCY_PATTERN.fullmatch(value["currency"]) is not None
    )
