import pytest

from tadu.fact_predicate import FactPredicate
from tadu.fact_value_problem import fact_value_problem


def _p(kind: str) -> FactPredicate:
    return FactPredicate(kind, ("open", "shut"), None)


@pytest.mark.parametrize(
    ("kind", "value"),
    [
        ("bool", False),
        ("date", "2026-03-14"),
        ("money", {"amount": "1.5", "currency": "EUR"}),
        ("number", "7.25"),
        ("text", "x"),
        ("enum", "open"),
        ("date", None),
    ],
)
def test_clean(kind: str, value: object) -> None:
    assert fact_value_problem(value, _p(kind)) is None


@pytest.mark.parametrize(
    ("kind", "value"),
    [
        ("bool", "true"),
        ("date", "2026-02-30"),
        ("money", {"amount": "1.234", "currency": "EUR"}),
        ("money", {"amount": 1.5, "currency": "EUR"}),
        ("money", {"amount": "1", "currency": "EUR", "x": 1}),
        ("money", {"amount": "1", "currency": "eur"}),
        ("money", {"amount": "1", "currency": 3}),
        ("money", "1 EUR"),
        ("number", 7.25),
        ("number", "1e5"),
        ("text", 4),
        ("enum", "closed"),
    ],
)
def test_problem_names_value(kind: str, value: object) -> None:
    assert (fact_value_problem(value, _p(kind)) or "").startswith(f"value: must be of type {kind}")


def test_enum_lists_values() -> None:
    assert "open, shut" in (fact_value_problem("x", _p("enum")) or "")
