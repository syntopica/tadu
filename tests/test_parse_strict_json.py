import pytest

from tadu.parse_strict_json import parse_strict_json
from tadu.strict_json_error import StrictJsonError


@pytest.mark.parametrize("text", ['{"a":1,"a":2}', '{"a":NaN}', '{"a":Infinity}', '{"a":1.5}'])
def test_rejects(text: str) -> None:
    with pytest.raises(StrictJsonError):
        parse_strict_json(text)


def test_accepts_plain_json() -> None:
    assert parse_strict_json('{"a":1,"b":"x"}') == {"a": 1, "b": "x"}
