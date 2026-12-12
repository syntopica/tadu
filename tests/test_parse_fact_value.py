import pytest

from tadu.fact_predicate import FactPredicate
from tadu.parse_fact_value import parse_fact_value


def _p(kind: str, values: tuple[str, ...] = ()) -> FactPredicate:
    return FactPredicate(kind, values, None)


def test_good_values() -> None:
    assert parse_fact_value("true", _p("bool")) is True
    assert parse_fact_value("false", _p("bool")) is False
    assert parse_fact_value("2026-03-14", _p("date")) == "2026-03-14"
    assert parse_fact_value("95 EUR", _p("money")) == {"amount": "95", "currency": "EUR"}
    assert parse_fact_value("-1.5", _p("money")) == {"amount": "-1.5", "currency": "EUR"}
    assert parse_fact_value("12.375", _p("number")) == "12.375"
    assert parse_fact_value("hello world", _p("text")) == "hello world"
    assert parse_fact_value("shut", _p("enum", ("open", "shut"))) == "shut"


def test_null_literal() -> None:
    assert parse_fact_value("null", _p("date")) is None


def test_money_in_european_form_names_the_expected_form() -> None:
    with pytest.raises(ValueError, match=r"1234\.56"):
        parse_fact_value("1.234,56", _p("money"))


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("2026-02-30", "date"),
        ("yes", "bool"),
        ("1,5", "number"),
        ("closed", "enum"),
        ("5 euro", "money"),
    ],
)
def test_refused(text: str, kind: str) -> None:
    with pytest.raises(ValueError, match=kind):
        parse_fact_value(text, _p(kind, ("open", "shut")))


def test_enum_message_lists_values() -> None:
    with pytest.raises(ValueError, match="open, shut"):
        parse_fact_value("x", _p("enum", ("open", "shut")))
