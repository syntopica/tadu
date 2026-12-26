"""The link of an adopted source follows its task to another repository."""

from pathlib import Path

import pytest
from adopt_argv import adopt_argv
from git_repo import git
from source_checkouts import SourceWorkspace
from source_workspace import source_workspace
from stopped_before_closing import stopped_before_closing

from tadu.cli import main
from tadu.history_error import HistoryError
from tadu.linked_task import LinkedTask
from tadu.stable_task_id import stable_task_id
from tadu.workspace_error import WorkspaceError

ITEM: dict[str, dict[str, object]] = {"a": {"state": "open", "revision": "r1"}}


def adopted(tmp_path: Path) -> tuple[SourceWorkspace, str, LinkedTask]:
    """A workspace with one source adopted in `shop`: its task's id and its link's entry."""
    work = source_workspace(tmp_path, ITEM)
    assert main([*adopt_argv(work), "--write"]) == 0
    ((entry,),) = (link.tasks for link in work.links())
    return work, entry.task, entry


def move(work: SourceWorkspace, task: str, *options: str) -> int:
    scope = ["--workspace", str(work.root), "--repository", "shop", "--to", "blog"]
    return main(["move", task, *scope, *options])


def refused(*_: object, **__: object) -> str:
    msg = "the remote refused"
    raise HistoryError(msg)


def test_the_link_follows_the_task(tmp_path: Path) -> None:
    work, task, entry = adopted(tmp_path)
    before = work.links()
    assert move(work, task) == 0
    assert (work.links(), work.open_tasks("blog")) == (before, [])
    assert move(work, task, "--write") == 0
    new_id = stable_task_id("move", task)
    ((moved,),) = (link.tasks for link in work.links())
    assert moved == LinkedTask("blog", new_id, entry.mark)
    assert [held["id"] for held in work.open_tasks("blog")] == [new_id]
    assert work.open_tasks("shop") == []
    message = git(work.root, "log", "-1", "--format=%s", "origin/main")
    assert message == "chore: move the task of a source\n"


def test_a_refused_push_leaves_the_task_open_and_a_retry_finishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    work, task, _ = adopted(tmp_path)
    capsys.readouterr()
    with monkeypatch.context() as patch:
        patch.setattr("tadu.publish_link.run_remote_git", refused)
        assert move(work, task, "--write") == 2
    said = capsys.readouterr().err
    assert "run the same command again to finish" in said
    assert "check that you may push to that branch" in said
    assert (len(work.open_tasks("shop")), len(work.open_tasks("blog"))) == (1, 1)
    assert move(work, task, "--write") == 0
    assert (len(work.open_tasks("shop")), len(work.open_tasks("blog"))) == (0, 1)
    assert work.links()[0].tasks[0].repository == "blog"


def test_a_workspace_that_cannot_be_read_says_how_to_go_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def unreadable(*_: object) -> None:
        msg = "the workspace changed"
        raise WorkspaceError(msg)

    work, task, _ = adopted(tmp_path)
    monkeypatch.setattr("tadu.publish_link_move.publish_link", unreadable)
    capsys.readouterr()
    assert move(work, task, "--write") == 2
    said = capsys.readouterr().err
    assert "the workspace changed" in said
    assert said.endswith("run the same command again to finish\n")


def test_a_link_already_moved_is_not_published_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    work, task, _ = adopted(tmp_path)
    with stopped_before_closing(monkeypatch):
        move(work, task, "--write")
    assert work.links()[0].tasks[0].repository == "blog"
    assert len(work.open_tasks("shop")) == 1
    with monkeypatch.context() as patch:
        patch.setattr("tadu.publish_link.run_remote_git", refused)
        assert move(work, task, "--write") == 0
    assert work.open_tasks("shop") == []


def test_a_released_source_does_not_hold_the_task(tmp_path: Path) -> None:
    work, task, entry = adopted(tmp_path)
    assert main(["release", "mail:a", "--workspace", str(work.root), "--write"]) == 0
    assert move(work, task, "--write") == 0
    assert work.links()[0].tasks == (entry,)


def test_without_the_workspace_of_the_link_it_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work, task, _ = adopted(tmp_path)
    shop, blog = (str(work.repositories[key]) for key in ("shop", "blog"))
    assert main(["move", task, "--root", shop, "--to", blog, "--write"]) == 2
    assert "move it on the command line with --workspace" in capsys.readouterr().err
    git(work.root, "pull", "-q", "--rebase", "origin", "main")
    git(work.root, "rm", "-q", "-r", "source-links")
    git(work.root, "commit", "-q", "-m", "Lose the link")
    git(work.root, "push", "-q", "origin", "main")
    assert move(work, task, "--write") == 2
    assert "give the --workspace it was adopted in" in capsys.readouterr().err
    assert (len(work.open_tasks("shop")), work.open_tasks("blog")) == (1, [])
