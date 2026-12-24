"""Commands that write a task say what doctor will report because of it."""

from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main

NOTE = "note: tadu doctor will report"
TRIAGED = ("--category", "core", "--type", "bug", "--priority", "normal")


@pytest.mark.parametrize("write", [True, False])
def test_add_says_it_with_and_without_write(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], *, write: bool
) -> None:
    root = task_backlog(tmp_path, [])
    argv = ["add", str(root), "--title", "Fix it", *TRIAGED, "--milestone", "m1"]
    assert main([*argv, "--write"] if write else argv) == 0
    said = f"tadu add: {NOTE} J019: milestone 'm1' is not declared in tadu.json\n"
    assert capsys.readouterr().err == said


@pytest.mark.parametrize(
    ("command", "argv", "code"),
    [
        ("claim", ("--as", "agent:a"), "J023"),
        ("set", ("queue=ready", "--root", "."), "J023"),
        ("close", ("--evidence", "key AKIA" + "Q7XJ" * 4), "J017"),
    ],
)
def test_a_change_of_a_task_says_it(  # noqa: PLR0913, PLR0917 - two fixtures and the case
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    command: str,
    argv: tuple[str, ...],
    code: str,
) -> None:
    monkeypatch.chdir(task_backlog(tmp_path, [sample_task(1, kind="later")]))
    named = ["--id", sample_id(1)] if command == "close" else [sample_id(1)]
    assert main([command, *named, *argv, "--write"]) == 0
    assert f"tadu {command}: {NOTE} {code}: " in capsys.readouterr().err


def test_a_clean_change_says_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    assert main(["claim", sample_id(1), "--root", str(root), "--as", "agent:a", "--write"]) == 0
    assert capsys.readouterr().err == ""
