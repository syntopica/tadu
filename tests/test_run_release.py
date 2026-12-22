import json
from dataclasses import replace
from pathlib import Path

import pytest
from add_sample_link import add_sample_link
from adopt_argv import adopt_argv
from git_repo import commit, git
from remote_workspace import remote_workspace
from sample_link import LINK
from source_workspace import source_workspace

import tadu.run_release
from tadu.cli import main
from tadu.local_today import local_today
from tadu.publish_link import publish_link
from tadu.run_remote_git import run_remote_git
from tadu.source_link_text import source_link_text


def release_argv(workspace: Path, source: str = "mail:a") -> list[str]:
    return ["release", source, "--workspace", str(workspace)]


def test_releasing_an_adopted_source(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    work = source_workspace(tmp_path, {"a": {"state": "open", "revision": "r1"}})
    assert main([*adopt_argv(work), "--write"]) == 0
    (link,), tasks = work.links(), work.open_tasks("shop")
    requests = work.provider / "requests.jsonl"
    requests.unlink()
    capsys.readouterr()
    assert main(release_argv(work.root)) == 0
    assert "add --write" in capsys.readouterr().out
    assert work.links() == (link,)
    assert main([*release_argv(work.root), "--write", "--json"]) == 0
    said = json.loads(capsys.readouterr().out)
    (released,) = work.links()
    day = local_today().isoformat()
    assert (released.name, released.tasks, released.released) == (link.name, link.tasks, day)
    assert (said["source"], said["released"], said["written"]) == ("mail:a", day, True)
    assert said["tasks"] == [f"shop {link.tasks[0].task}"]
    assert work.open_tasks("shop") == tasks
    assert not requests.exists()


def test_a_stale_clone_finds_no_active_link(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    bare, clone = remote_workspace(tmp_path)
    publish_link(clone, add_sample_link, "Link")
    git(tmp_path, "clone", "-q", str(bare), "stale")
    assert main([*release_argv(clone), "--write"]) == 0
    before = git(bare, "rev-parse", "main")
    capsys.readouterr()
    assert main([*release_argv(tmp_path / "stale"), "--write"]) == 2
    err = capsys.readouterr().err
    assert "no active link for mail:a: it was released on" in err
    assert "without --write" not in err
    assert main([*release_argv(clone, "gone:b"), "--write"]) == 2
    assert "no active link for gone:b" in capsys.readouterr().err
    assert main(release_argv(clone, "nothing")) == 2
    assert "PROVIDER:ID" in capsys.readouterr().err
    assert git(bare, "rev-parse", "main") == before


def test_two_active_links_are_merged_not_dropped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    bare, clone = remote_workspace(tmp_path)
    publish_link(clone, add_sample_link, "Link")
    git(clone, "pull", "-q", "--rebase", "origin", "main")
    text = source_link_text(replace(LINK, name="second.json"))
    commit(clone, {"source-links/second.json": text}, "Second")
    git(clone, "push", "-q", "origin", "main")
    before = git(bare, "rev-parse", "main")
    assert main([*release_argv(clone, LINK.source), "--write"]) == 2
    err = capsys.readouterr().err
    assert "2 active links" in err
    assert "merge their `tasks` into one file, delete the others" in err
    assert git(bare, "rev-parse", "main") == before


def test_what_stops_the_publish(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    bare, clone = remote_workspace(tmp_path)
    publish_link(clone, add_sample_link, "Link")
    git(tmp_path, "clone", "-q", str(bare), "other")
    other = tmp_path / "other"

    def overtaken(root: Path, args: tuple[str, ...], *, seconds: float) -> str:
        commit(other, {}, "Meanwhile")
        git(other, "push", "-q", "origin", "main")
        return run_remote_git(root, args, seconds=seconds)

    with monkeypatch.context() as patch:
        patch.setattr("tadu.publish_link.run_remote_git", overtaken)
        assert main([*release_argv(clone), "--write"]) == 2
    err = capsys.readouterr().err
    assert "the link was not published" in err
    assert "without --write first" in err
    assert "adopted again" in err
    assert "is safe" not in err
    assert "may push to that branch" in err
    assert "--dry-run` in the workspace" not in err
    assert git(bare, "log", "--format=%s", "-3", "main").split() == ["Meanwhile"] * 2 + ["Link"]

    def bad_file_first(*args: object) -> object:
        commit(other, {"source-links/x.json": "{"}, "Bad")
        git(other, "push", "-q", "origin", "main")
        return publish_link(*args)  # type: ignore[arg-type]

    with monkeypatch.context() as patch:
        patch.setattr(tadu.run_release, "publish_link", bad_file_first)
        assert main([*release_argv(clone), "--write"]) == 2
    assert "x.json" in capsys.readouterr().err
    assert git(bare, "log", "-1", "--format=%s", "main") == "Bad\n"
    assert main(release_argv(clone)) == 2
    assert "x.json" in capsys.readouterr().err
