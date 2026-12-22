from pathlib import Path

import pytest
from git_repo import commit, git
from remote_repo import remote_repo

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.linked_task import LinkedTask
from tadu.publish_link import publish_link
from tadu.remote_tip import RemoteTip
from tadu.run_remote_git import run_remote_git
from tadu.source_link import SourceLink

TASK = LinkedTask(
    "shop",
    "t-22222222-2222-4222-8222-222222222222",
    "urn:uuid:11111111-1111-4111-8111-111111111111",
)
LINK = SourceLink("0b6f.json", "mail:a", "r1", (TASK,), None)


def add(_links: tuple[SourceLink, ...]) -> SourceLink:
    return LINK


def push_then_fail(root: Path, args: tuple[str, ...], *, seconds: float) -> str:
    run_remote_git(root, args, seconds=seconds)
    msg = "To https://ana:secret@example.com/a/b"
    raise HistoryError(msg)


def fail_push(_root: Path, _args: tuple[str, ...], *, seconds: float) -> str:
    assert seconds == 1800
    msg = "To https://ana:secret@example.com/a/b"
    raise HistoryError(msg)


def test_a_push_whose_answer_was_lost_counts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bare, clone = remote_repo(tmp_path)
    monkeypatch.setattr("tadu.publish_link.run_remote_git", push_then_fail)
    assert publish_link(clone, add, "chore: link a source") == LINK
    assert git(bare, "rev-list", "--count", "main") == "2\n"


def test_an_outcome_that_cannot_be_checked_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, clone = remote_repo(tmp_path)
    fetched: list[Path] = []

    def fetch_once(directory: Path) -> RemoteTip:
        if fetched:
            msg = "origin could not be reached"
            raise HistoryError(msg)
        fetched.append(directory)
        return fetch_remote_tip(directory)

    monkeypatch.setattr("tadu.publish_link.run_remote_git", fail_push)
    monkeypatch.setattr("tadu.publish_link.fetch_remote_tip", fetch_once)
    with pytest.raises(HistoryError) as raised:
        publish_link(clone, add, "chore: link a source")
    said = "not known whether the link was published; run the command again"
    assert str(raised.value) == said
    assert raised.value.__suppress_context__


def test_source_links_that_is_a_file_is_not_replaced(tmp_path: Path) -> None:
    bare, clone = remote_repo(tmp_path)
    commit(clone, {"source-links": "notes\n"}, "Notes")
    git(clone, "push", "-q", "origin", "main")
    with pytest.raises(HistoryError, match="source-links on origin is not a folder"):
        publish_link(clone, add, "chore: link a source")
    assert git(bare, "show", "main:source-links") == "notes\n"
