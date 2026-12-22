from dataclasses import replace
from pathlib import Path

import pytest
from git_repo import git
from settle_task import settle_task
from source_workspace import source_workspace

import tadu.remote_reader
from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.fetched_workspace import fetched_workspace
from tadu.history_error import HistoryError
from tadu.load_local_config import load_local_config
from tadu.remote_reader import RemoteReader


def test_each_repository_is_fetched_once_and_failures_say_why(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    work = source_workspace(tmp_path, {})
    task, linked = settle_task(1)
    work.push_task("shop", task)
    git(work.repositories["blog"], "remote", "set-url", "origin", str(tmp_path / "gone"))
    workspace = fetched_workspace(work.root)[0]
    local = load_local_config(work.root, workspace)
    fetched: list[Path] = []

    def counted(directory: Path, *args: str | None) -> object:
        fetched.append(directory)
        return fetch_remote_tip(directory, *args)

    monkeypatch.setattr(tadu.remote_reader, "fetch_remote_tip", counted)
    reader = RemoteReader(workspace, local)
    assert reader.task(linked).state == "done"
    assert reader.task(settle_task(2)[1]).state == "absent"
    blog = replace(linked, repository="blog")
    assert reader.task(blog).state == "unreadable"
    assert reader.task(blog).reason == "blog: origin could not be reached"
    assert len(fetched) == 2
    unknown = reader.task(replace(linked, repository="gone"))
    assert (unknown.state, unknown.reason) == ("unreadable", "gone: not in the workspace")
    elsewhere = RemoteReader(workspace, replace(local, paths={}))
    assert elsewhere.task(linked).reason == "shop: no checkout on this machine"

    def broken(*_: object) -> object:
        msg = "git cat-file ended early"
        raise HistoryError(msg)

    monkeypatch.setattr(tadu.remote_reader, "read_remote_task", broken)
    assert reader.task(linked).reason == "shop: git cat-file ended early"
