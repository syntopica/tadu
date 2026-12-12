from tadu.fact_usage_error import FactUsageError


def test_message() -> None:
    assert str(FactUsageError("x")) == "x"
