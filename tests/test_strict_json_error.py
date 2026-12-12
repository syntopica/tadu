from tadu.strict_json_error import StrictJsonError


def test_is_a_value_error() -> None:
    assert issubclass(StrictJsonError, ValueError)
