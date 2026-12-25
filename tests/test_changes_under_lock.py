"""Commands that change a backlog read it once they hold its lock, not before."""

import contextlib
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.backlog_lock import backlog_lock
from tadu.cli import main

FIRST, SECOND, THIRD = (
    f"- [ ] {name} item\n\n  ID: {sample_id(number)}\n\n"
    for number, name in enumerate(("First", "Second", "Third"), 1)
)


def another_first(change: Callable[[], object]) -> Callable[[Path], object]:
    """A lock that is free only after another command made `change`."""

    @contextlib.contextmanager
    def lock(root: Path) -> Iterator[None]:
        change()
        with backlog_lock(root):
            yield

    return lock


@pytest.mark.parametrize(
    ("argv", "module"),
    [
        (["close", "--id", sample_id(2), "--evidence", "ok"], "run_close"),
        (["mark", "--id", sample_id(2), "--priority", "high"], "run_todo_change"),
        (["claim", sample_id(2), "--as", "ana", "--root"], "run_todo_change"),
    ],
    ids=["close", "mark", "claim"],
)
def test_the_item_named_is_the_one_changed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, argv: list[str], module: str
) -> None:
    todo = tmp_path / "TODO.md"
    todo.write_text(f"# TODO\n\n{FIRST}{SECOND}{THIRD}")
    (tmp_path / "TODO_LOG.md").write_text("# Log\n\n<!-- tadu:log v1 since 2026-01-01 -->\n")
    without_first = another_first(lambda: todo.write_text(f"# TODO\n\n{SECOND}{THIRD}"))
    monkeypatch.setattr(f"tadu.{module}.backlog_lock", without_first)
    assert main([*argv, str(tmp_path), "--write"]) == 0
    assert THIRD.strip() in todo.read_text()
    assert f"{SECOND}{THIRD}" not in todo.read_text()


def test_a_mark_keeps_what_another_command_wrote(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    other = ["set", sample_id(1), "notes+=Theirs.", "--root", str(root), "--write"]
    monkeypatch.setattr(
        "tadu.mark_command.with_backlog_lock",
        lambda _, run: main(other) or run(),
    )
    assert main(["mark", "--id", sample_id(1), "--priority", "high", str(root), "--write"]) == 0
    text = (root / f".tadu/open/{sample_id(1)}.json").read_text()
    assert "Theirs." in text
    assert '"priority": "high"' in text
