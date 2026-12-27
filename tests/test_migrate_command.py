"""What tadu migrate checks before its first write, and what a stopped one leaves to finish."""

import subprocess
from pathlib import Path

import pytest
from git_repo import commit, git, git_repo
from legacy_backlog import legacy_backlog
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main

TODO = "# TODO\n\n## Core\n\n- [ ] A thing to do.\n"
LOG = "# TODO log\n\n## 2026-01\n\n- [x] 2026-01-02 A thing done.\n  Evidence: seen.\n"


def test_a_dry_run_shows_the_move_and_what_the_files_bring(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = legacy_backlog(tmp_path, [sample_task(1)])
    (root / "TODO.md").write_text(TODO)
    assert main(["migrate", str(root)]) == 0
    out = capsys.readouterr().out
    assert "would move todo to .tadu" in out
    assert "would remove TODO.md" in out


def test_nothing_moves_when_the_second_step_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = legacy_backlog(tmp_path, [sample_task(1)])
    (root / "TODO.md").write_text(TODO)
    (root / "todo" / "open" / "t-broken.json").write_text("{")
    assert main(["migrate", str(root), "--write"]) == 2
    assert "fix it first" in capsys.readouterr().err
    assert (root / "todo" / "tadu.json").is_file()


def test_an_archived_year_left_alone_is_reported_and_brought_in(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [])
    year = root / "docs" / "todo-log" / "2025.md"
    year.parent.mkdir(parents=True)
    year.write_text(LOG)
    main(["doctor", str(root)])
    assert "C004" in capsys.readouterr().out
    assert main(["migrate", str(root), "--write"]) == 0
    assert not year.exists()
    assert len([*(root / ".tadu" / "closed").iterdir()]) == 1


def test_an_ignored_folder_of_closed_tasks_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_repo(tmp_path)
    (root / "TODO.md").write_text(TODO)
    (root / "TODO_LOG.md").write_text(LOG)
    (root / ".gitignore").write_text(".tadu/closed/\n")
    assert main(["migrate", str(root), "--write"]) == 2
    assert "make .gitignore treat both alike first" in capsys.readouterr().err
    assert (root / "TODO_LOG.md").is_file()


@pytest.mark.parametrize("beside", [False, True])
def test_an_unfinished_merge_of_the_log_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], *, beside: bool
) -> None:
    root = git_repo(tmp_path)
    commit(root, {"TODO.md": TODO, "TODO_LOG.md": LOG}, "Base")
    git(root, "checkout", "-q", "-b", "side")
    commit(root, {"TODO_LOG.md": f"{LOG}Side.\n"}, "Side")
    git(root, "checkout", "-q", "main")
    commit(root, {"TODO_LOG.md": f"{LOG}Main.\n"}, "Main")
    with pytest.raises(subprocess.CalledProcessError):
        git(root, "merge", "-q", "side")
    if beside:
        task_backlog(root, [])
    assert main(["migrate", str(root), "--write"]) == 2
    assert "finish the merge first" in capsys.readouterr().err


def test_an_empty_folder_waiting_for_the_backlog_is_used(tmp_path: Path) -> None:
    git_repo(tmp_path)
    commit(tmp_path, {"TODO.md": TODO}, "Start")
    (tmp_path / ".tadu").mkdir()
    assert main(["migrate", str(tmp_path), "--write"]) == 0
    assert len(list((tmp_path / ".tadu" / "open").glob("*.json"))) == 1
    assert not (tmp_path / "TODO.md").exists()


def test_an_empty_folder_waiting_for_the_whole_of_todo_is_used(tmp_path: Path) -> None:
    root = legacy_backlog(tmp_path, [sample_task(1)])
    (root / ".tadu").mkdir()
    assert main(["migrate", str(root), "--write"]) == 0
    assert len(list((root / ".tadu" / "open").glob("*.json"))) == 1
    assert not (root / "todo").exists()


def test_the_history_index_goes_with_the_backlog(tmp_path: Path) -> None:
    git_repo(tmp_path)
    commit(tmp_path, {"TODO.md": TODO, "TODO_HISTORY_INDEX.jsonl": "{}\n"}, "Start")
    assert main(["migrate", str(tmp_path), "--write"]) == 0
    assert (tmp_path / ".tadu" / "history-index.jsonl").read_text() == "{}\n"
    assert not (tmp_path / "TODO_HISTORY_INDEX.jsonl").exists()
