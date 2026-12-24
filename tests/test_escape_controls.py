import json

import pytest

from tadu.escape_controls import escape_controls


@pytest.mark.parametrize(
    ("text", "shown"),
    [
        ("\x1b[2J", "\\u001b[2J"),
        ("a\rb", "a\\u000db"),
        ("\x07\x7f\x9b", "\\u0007\\u007f\\u009b"),
        ("tab\tline\ncrlf\r\n", "tab\tline\ncrlf\r\n"),
        ("Señal \u200d \U0001f600", "Señal \u200d \U0001f600"),
    ],
)
def test_only_control_characters_change(text: str, shown: str) -> None:
    assert escape_controls(text) == shown


def test_json_output_still_reads_back() -> None:
    line = json.dumps({"title": "a\x9bb\x7f"}, ensure_ascii=False)
    assert json.loads(escape_controls(line)) == {"title": "a\x9bb\x7f"}
