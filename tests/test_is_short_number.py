from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.is_short_number import is_short_number


def test_a_number_python_can_read() -> None:
    assert is_short_number("45")
    assert not any(is_short_number(text) for text in ("", "4x", "-4", "²", "9" * 5000))


def test_set_refuses_an_estimate_of_thousands_of_digits(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = task_backlog(tmp_path, [sample_task(1)])
    asked = ["set", sample_id(1), f"estimate={'9' * 5000}", "--root", str(repo)]
    assert main(asked) == 2
    assert "estimate must be a whole number of minutes" in capsys.readouterr().err
