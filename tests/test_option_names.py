"""An option is taken only by its whole name, and one with two names has one value."""

from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main

ADD = ["add", "--title", "New", "--category", "core"]


@pytest.mark.parametrize(
    "argv",
    [
        [*ADD, "--prio", "high"],
        ["list", "--jso"],
        ["fact", "list", "--jso"],
        ["--no-conf", "list"],
    ],
)
def test_an_abbreviation_is_an_unknown_option(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
) -> None:
    monkeypatch.chdir(task_backlog(tmp_path, []))
    with pytest.raises(SystemExit) as stop:
        main(argv)
    assert stop.value.code == 2
    assert "unrecognized arguments" in capsys.readouterr().err


@pytest.mark.parametrize("command", [ADD, ["mark", "--id", sample_id(1)]])
def test_two_days_for_one_key_are_refused(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    command: list[str],
) -> None:
    monkeypatch.chdir(task_backlog(tmp_path, [sample_task(1)]))
    day = ["--not-before", "2027-01-01"]
    with pytest.raises(SystemExit) as stop:
        main([*command, *day, "--defer-until", "2027-02-01"])
    assert stop.value.code == 2
    assert "given twice with different values" in capsys.readouterr().err
    assert main([*command, *day, "--defer-until", "2027-01-01"]) == 0
