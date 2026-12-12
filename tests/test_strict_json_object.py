import pytest

from tadu.strict_json_error import StrictJsonError
from tadu.strict_json_object import strict_json_object


def test_builds_a_dict_and_refuses_a_repeat() -> None:
    assert strict_json_object([("a", 1), ("b", 2)]) == {"a": 1, "b": 2}
    with pytest.raises(StrictJsonError, match="duplicate key 'a'"):
        strict_json_object([("a", 1), ("a", 2)])
