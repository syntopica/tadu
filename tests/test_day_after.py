from datetime import date
from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.day_after import day_after

DAY = date(2026, 11, 18)


@pytest.mark.parametrize(
    ("days", "reached"),
    [
        (0, DAY),
        (14, date(2026, 12, 2)),
        (-18, date(2026, 10, 31)),
        (9_999_999, date.max),
        (10**30, date.max),
        (-9_999_999, date.min),
        (-(10**30), date.min),
    ],
)
def test_a_day_never_leaves_the_calendar(days: int, reached: date) -> None:
    assert day_after(DAY, days) == reached


@pytest.mark.parametrize(
    "command",
    [
        ["list", "--done-days", "999999"],
        ["feed", "--done-days", "99999999999"],
        ["list", "--due-within", "99999999"],
        ["urgent", "--days", "99999999999999"],
        ["archive"],
        ["doctor"],
    ],
    ids=" ".join,
)
def test_a_window_longer_than_the_calendar_holds_everything(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], command: list[str]
) -> None:
    config = {"tadu": 2, "categories": {"core": "Core"}, "archive": {"after_days": 999_999}}
    old = sample_task(1, "done", closed="1999-01-01")
    due = sample_task(2, due="9999-12-31")
    task_backlog(tmp_path, [old, due], config)
    assert main([command[0], str(tmp_path), *command[1:]]) == 0
    out = capsys.readouterr().out
    if command[0] == "archive":
        assert out == "tadu archive: 0 moves (dry run: add --write)\n"
    elif command[0] != "doctor":
        assert ("Task 1" if "--done-days" in command else "Task 2") in out
