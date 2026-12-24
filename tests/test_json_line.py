import json

import pytest

from tadu.json_line import json_line


@pytest.mark.parametrize(
    ("message", "line"),
    [({"a": "ñ"}, '{"a": "ñ"}\n'), ({"a": "ñ\ud800"}, '{"a": "\\u00f1\\ud800"}\n')],
    ids=["text", "half a character"],
)
def test_a_line_utf_8_can_hold(message: object, line: str) -> None:
    assert json_line(message) == line
    assert json.loads(json_line(message).encode()) == message
