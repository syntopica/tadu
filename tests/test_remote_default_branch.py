from pathlib import Path

import pytest

from tadu.history_error import HistoryError
from tadu.remote_default_branch import remote_default_branch


def says(monkeypatch: pytest.MonkeyPatch, out: str) -> None:
    monkeypatch.setattr("tadu.remote_default_branch.run_remote_git", lambda *_: out)


def test_the_branch_head_points_at(monkeypatch: pytest.MonkeyPatch) -> None:
    says(
        monkeypatch,
        "ref: refs/heads/old\trefs/remotes/origin/HEAD\nref: refs/heads/next\tHEAD\nabc\tHEAD\n",
    )
    assert remote_default_branch(Path()) == "next"


def test_a_detached_head_names_no_branch(monkeypatch: pytest.MonkeyPatch) -> None:
    says(monkeypatch, "abc\tHEAD\n")
    with pytest.raises(HistoryError, match="names no default branch"):
        remote_default_branch(Path())
