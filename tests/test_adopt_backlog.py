from pathlib import Path

import pytest
from git_repo import git
from source_workspace import source_workspace

from tadu.adopt_backlog import adopt_backlog
from tadu.history_error import HistoryError
from tadu.repository_entry import RepositoryEntry
from tadu.task_command_error import TaskCommandError

SHOP = RepositoryEntry("shop", None)


def test_the_backlog_of_a_checkout_with_a_remote(tmp_path: Path) -> None:
    clone = source_workspace(tmp_path, {}).repositories["shop"]
    assert adopt_backlog(clone, SHOP) == clone.resolve()


def test_no_remote(tmp_path: Path) -> None:
    clone = source_workspace(tmp_path, {}).repositories["shop"]
    git(clone, "remote", "remove", "origin")
    with pytest.raises(HistoryError, match="repository shop"):
        adopt_backlog(clone, SHOP)


def test_a_format_1_backlog(tmp_path: Path) -> None:
    clone = source_workspace(tmp_path, {}).repositories["shop"]
    (clone / ".tadu" / "tadu.json").unlink()
    (clone / "TODO.md").write_text("# TODO\n")
    with pytest.raises(TaskCommandError, match=r"no .tadu/tadu\.json"):
        adopt_backlog(clone, SHOP)
