from tadu.fact_value_types import FACT_VALUE_TYPES


def test_value_types() -> None:
    assert FACT_VALUE_TYPES == ("bool", "date", "money", "number", "text", "enum")
