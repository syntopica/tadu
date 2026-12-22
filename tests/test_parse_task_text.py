from pathlib import Path

import pytest

from tadu.parse_task_text import parse_task_text
from tadu.task_file_error import TaskFileError


def test_the_text_and_path_are_kept() -> None:
    file = parse_task_text(Path("open/t.json"), '{"tadu": 2}')
    assert (file.path, file.text, file.task, file.writable) == (
        Path("open/t.json"),
        '{"tadu": 2}',
        {"tadu": 2},
        True,
    )
    assert not parse_task_text(Path("t.json"), '{"tadu": 3}').writable


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("{", "not JSON"),
        ("[]", "not a JSON object"),
        ('{"tadu": true}', "no integer tadu version"),
        ('{"tadu": 1}', "not a task file version"),
    ],
)
def test_what_is_not_a_task(text: str, reason: str) -> None:
    with pytest.raises(TaskFileError, match=reason):
        parse_task_text(Path("t.json"), text)
