import contextlib
import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fact_dir import fact_dir
from git_repo import git_repo
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.canonical_task_text import canonical_task_text
from tadu.cli import main
from tadu.fmt_task_files import fmt_task_files
from tadu.task_command_error import TaskCommandError


@pytest.fixture
def messy(tmp_path: Path) -> Path:
    root = task_backlog(tmp_path, [sample_task(1), sample_task(2)])
    path = root / ".tadu" / "open" / f"{sample_id(1)}.json"
    path.write_text(json.dumps(sample_task(1)))
    return path


def test_only_the_file_out_of_form_is_rewritten(messy: Path) -> None:
    todo = messy.parent.parent
    before = messy.read_text()
    assert fmt_task_files(todo, write=False) == (messy,)
    assert messy.read_text() == before
    assert fmt_task_files(todo, write=True) == (messy,)
    assert messy.read_text() == canonical_task_text(sample_task(1))
    assert fmt_task_files(todo, write=True) == ()


def test_a_file_changed_meanwhile_is_kept(messy: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("tadu.fmt_task_files.backlog_unchanged", lambda *_: False)
    before = messy.read_text()
    with pytest.raises(TaskCommandError, match=f"stopped at {messy.name}"):
        fmt_task_files(messy.parent.parent, write=True)
    assert messy.read_text() == before


def test_fmt_holds_one_lock_at_a_time(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = task_backlog(git_repo(tmp_path), [sample_task(1)])
    folders = [fact_dir(root), fact_dir(root)]
    held: list[Path] = []
    taken: list[Path] = []

    @contextlib.contextmanager
    def record(path: Path) -> Iterator[None]:
        assert held == []
        held.append(path)
        taken.append(path)
        yield
        held.pop()

    monkeypatch.setattr("tadu.with_backlog_lock.backlog_lock", record)
    monkeypatch.setattr("tadu.fmt_fact_files.backlog_lock", record)
    assert main(["fmt", str(root), "--write"]) == 0
    assert taken[0] == root
    assert sorted(path.name for path in taken[1:]) == sorted(path.name for path in folders)
